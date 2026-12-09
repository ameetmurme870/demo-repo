"""Billing service: GST maths, multi-unit deduction, PDF+UPI QR, hold/returns, payment guard."""

import io
import uuid
from datetime import UTC, date, datetime
from urllib.parse import quote

import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.cache import hot_cache
from app.core.errors import AppError, NotFoundError
from app.models import (
    Business,
    CreditNote,
    DayClose,
    HeldBill,
    Invoice,
    InvoiceItem,
    Payment,
    PaymentCheck,
    Product,
    ProductUnit,
    ReturnRecord,
    StockMovement,
)
from app.schemas.billing import (
    DayCloseRequest,
    HoldBillRequest,
    InvoiceCreate,
    PaymentCreate,
    PaymentVerifyRequest,
    ReturnCreate,
)


def _build_upi_link(
    upi_id: str | None, business_name: str, amount: float, inv_no: str
) -> str | None:
    if not upi_id or amount <= 0:
        return None
    return (
        f"upi://pay?pa={quote(upi_id)}&pn={quote(business_name)}"
        f"&am={amount:.2f}&cu=INR&tn={quote(inv_no)}"
    )


def create_invoice_atomic(
    db: Session,
    business_id: uuid.UUID,
    payload: InvoiceCreate,
    created_by: str = "user",
) -> tuple[Invoice, list[InvoiceItem]]:
    """Create an invoice atomically with idempotency, multi-unit conversion, and stock lock."""
    existing = db.scalar(
        select(Invoice).where(
            Invoice.business_id == business_id,
            Invoice.idempotency_key == payload.idempotency_key,
        )
    )
    if existing:
        items = list(
            db.scalars(select(InvoiceItem).where(InvoiceItem.invoice_id == existing.id)).all()
        )
        return existing, items

    biz = db.scalar(select(Business).where(Business.id == business_id))
    if not biz:
        raise NotFoundError("Business not found.")

    subtotal = 0.0
    tax = 0.0
    pending_items: list[tuple[Product, float, float, str, float, float]] = []

    for item in payload.items:
        stmt = select(Product).where(
            Product.id == item.product_id,
            Product.business_id == business_id,
            Product.deleted_at.is_(None),
        )
        if db.bind and db.bind.dialect.name == "postgresql":
            stmt = stmt.with_for_update()
        product = db.scalar(stmt)
        if not product:
            raise NotFoundError(f"Product {item.product_id} not found.")

        unit_name = item.unit_name or product.unit
        factor = 1.0
        unit_price = item.unit_price or product.price

        if item.unit_name and item.unit_name.lower() != product.unit.lower():
            pu = db.scalar(
                select(ProductUnit).where(
                    ProductUnit.business_id == business_id,
                    ProductUnit.product_id == product.id,
                    func.lower(ProductUnit.unit_name) == item.unit_name.lower(),
                )
            )
            if not pu:
                raise AppError(
                    "INVALID_UNIT",
                    f"Unit '{item.unit_name}' not configured for {product.name}.",
                )
            factor = pu.factor_to_base
            if item.unit_price is None:
                unit_price = (
                    pu.price_wholesale
                    if (item.wholesale and pu.price_wholesale is not None)
                    else pu.price_retail
                )

        base_deduct = round(item.qty * factor, 4)
        if not payload.allow_negative_stock and product.stock_qty < base_deduct:
            raise AppError(
                "INSUFFICIENT_STOCK",
                f"Only {product.stock_qty} {product.unit} left for {product.name}.",
            )

        line_sub = round(item.qty * unit_price, 2)
        line_tax = round(line_sub * (product.gst_rate / 100.0), 2)
        line_total = round(line_sub + line_tax, 2)

        subtotal = round(subtotal + line_sub, 2)
        tax = round(tax + line_tax, 2)
        pending_items.append((product, base_deduct, item.qty, unit_name, unit_price, line_total))

    if payload.discount > subtotal + tax:
        raise AppError("INVALID_DISCOUNT", "Discount cannot exceed invoice total.")

    total = round(subtotal + tax - payload.discount, 2)
    paid_amount = payload.paid_amount if payload.paid_amount is not None else (
        total if payload.payment_method == "cash" else 0.0
    )

    if paid_amount >= total and payload.payment_method == "cash":
        status = "paid"
    elif paid_amount > 0 and payload.payment_method == "cash":
        status = "partial"
    else:
        status = "sent"

    cnt = db.scalar(select(func.count(Invoice.id)).where(Invoice.business_id == business_id)) or 0
    seq = cnt + 1
    invoice_no = f"INV-{date.today().year}-{seq:04d}"
    payment_link = _build_upi_link(biz.upi_id, biz.name, total, invoice_no)

    inv = Invoice(
        business_id=business_id,
        invoice_no=invoice_no,
        customer_id=payload.customer_id,
        subtotal=subtotal,
        tax=tax,
        discount=round(payload.discount, 2),
        total=total,
        paid_amount=round(paid_amount, 2) if payload.payment_method == "cash" else 0.0,
        status=status,
        payment_link=payment_link,
        created_by=created_by,
        idempotency_key=payload.idempotency_key,
    )
    db.add(inv)
    db.flush()

    created_items: list[InvoiceItem] = []
    for product, base_deduct, qty, unit_name, unit_price, line_total in pending_items:
        product.stock_qty = round(product.stock_qty - base_deduct, 4)
        db.add(
            StockMovement(
                business_id=business_id,
                product_id=product.id,
                change_qty=-base_deduct,
                reason="sale",
                ref_id=inv.id,
            )
        )
        inv_item = InvoiceItem(
            business_id=business_id,
            invoice_id=inv.id,
            product_id=product.id,
            qty=qty,
            unit_name=unit_name,
            unit_price=unit_price,
            gst_rate=product.gst_rate,
            line_total=line_total,
        )
        db.add(inv_item)
        created_items.append(inv_item)

    if paid_amount > 0 and payload.payment_method == "cash":
        db.add(
            Payment(
                business_id=business_id,
                invoice_id=inv.id,
                amount=round(paid_amount, 2),
                method="cash",
                verification_status="verified",
            )
        )

    db.commit()
    db.refresh(inv)
    hot_cache.invalidate_prefix(f"dash:{business_id}")
    return inv, created_items


def generate_invoice_pdf(db: Session, business_id: uuid.UUID, invoice_id: uuid.UUID) -> bytes:
    """Render a GST-ready invoice PDF with an embedded UPI QR code."""
    inv = db.scalar(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.business_id == business_id)
    )
    if not inv:
        raise NotFoundError("Invoice not found.")
    biz = db.scalar(select(Business).where(Business.id == business_id))
    items = list(
        db.execute(
            select(InvoiceItem, Product.name)
            .join(Product, Product.id == InvoiceItem.product_id)
            .where(InvoiceItem.invoice_id == inv.id)
        ).all()
    )

    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, height - 50, biz.name if biz else "UDYAM Shop")
    pdf.setFont("Helvetica", 10)
    if biz and biz.gstin:
        pdf.drawString(40, height - 66, f"GSTIN: {biz.gstin}")
    pdf.drawString(40, height - 82, f"Invoice: {inv.invoice_no}   Status: {inv.status.upper()}")
    pdf.drawString(40, height - 98, f"Date: {inv.date.strftime('%d/%m/%Y %H:%M')}")

    y = height - 130
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(40, y, "Item")
    pdf.drawString(260, y, "Qty")
    pdf.drawString(340, y, "Rate")
    pdf.drawString(420, y, "GST%")
    pdf.drawString(490, y, "Total")
    pdf.line(40, y - 5, width - 40, y - 5)

    y -= 22
    pdf.setFont("Helvetica", 10)
    for inv_item, prod_name in items:
        pdf.drawString(40, y, str(prod_name)[:35])
        pdf.drawString(260, y, f"{inv_item.qty:g} {inv_item.unit_name}")
        pdf.drawString(340, y, f"Rs {inv_item.unit_price:.2f}")
        pdf.drawString(420, y, f"{inv_item.gst_rate:g}%")
        pdf.drawString(490, y, f"Rs {inv_item.line_total:.2f}")
        y -= 18

    y -= 12
    pdf.line(320, y + 8, width - 40, y + 8)
    pdf.drawString(340, y - 6, f"Subtotal: Rs {inv.subtotal:.2f}")
    pdf.drawString(340, y - 22, f"GST Tax:  Rs {inv.tax:.2f}")
    pdf.drawString(340, y - 38, f"Discount: Rs {inv.discount:.2f}")
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(340, y - 58, f"TOTAL:    Rs {inv.total:.2f}")

    if inv.payment_link:
        qr_img = qrcode.make(inv.payment_link)
        qr_buf = io.BytesIO()
        qr_img.save(qr_buf, format="PNG")
        qr_buf.seek(0)
        pdf.drawImage(ImageReader(qr_buf), 40, y - 120, width=100, height=100)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(40, y - 132, "Scan with any UPI app to pay")

    pdf.showPage()
    pdf.save()
    return buf.getvalue()


def hold_bill(
    db: Session, business_id: uuid.UUID, user_id: uuid.UUID, payload: HoldBillRequest
) -> HeldBill:
    """Park a cart for later resumption."""
    held = HeldBill(
        business_id=business_id,
        customer_id=payload.customer_id,
        cart_json=payload.cart,
        created_by=user_id,
    )
    db.add(held)
    db.commit()
    db.refresh(held)
    return held


def resume_held_bill(
    db: Session, business_id: uuid.UUID, held_id: uuid.UUID
) -> dict[str, object]:
    """Pop and return a held bill cart."""
    held = db.scalar(
        select(HeldBill).where(HeldBill.id == held_id, HeldBill.business_id == business_id)
    )
    if not held:
        raise NotFoundError("Held bill not found.")
    data: dict[str, object] = {
        "id": str(held.id),
        "customer_id": str(held.customer_id) if held.customer_id else None,
        "cart": held.cart_json,
    }
    db.delete(held)
    db.commit()
    return data


def process_return(
    db: Session, business_id: uuid.UUID, invoice_id: uuid.UUID, payload: ReturnCreate
) -> CreditNote:
    """Process a return against an invoice, restock or record wastage, and create credit note."""
    inv = db.scalar(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.business_id == business_id)
    )
    if not inv:
        raise NotFoundError("Invoice not found.")

    inv_items = {
        item.product_id: item
        for item in db.scalars(
            select(InvoiceItem).where(InvoiceItem.invoice_id == inv.id)
        ).all()
    }

    refund_amount = 0.0
    for ret in payload.items:
        orig = inv_items.get(ret.product_id)
        if not orig or ret.qty > orig.qty:
            raise AppError("INVALID_RETURN", "Returned quantity exceeds original invoice item.")
        per_unit_total = orig.line_total / orig.qty
        refund_amount = round(refund_amount + per_unit_total * ret.qty, 2)

        product = db.scalar(select(Product).where(Product.id == ret.product_id))
        if product and ret.restock:
            product.stock_qty = round(product.stock_qty + ret.qty, 4)
            db.add(
                StockMovement(
                    business_id=business_id,
                    product_id=product.id,
                    change_qty=ret.qty,
                    reason="return",
                    ref_id=inv.id,
                )
            )
        elif product and not ret.restock:
            db.add(
                StockMovement(
                    business_id=business_id,
                    product_id=product.id,
                    change_qty=0.0,
                    reason="wastage",
                    ref_id=inv.id,
                )
            )

    db.add(
        ReturnRecord(
            business_id=business_id,
            invoice_id=inv.id,
            items_json=[i.model_dump(mode="json") for i in payload.items],
            refund_method=payload.refund_method,
            reason=payload.reason,
        )
    )
    note = CreditNote(
        business_id=business_id,
        invoice_id=inv.id,
        amount=refund_amount,
        reason=payload.reason,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def record_payment(
    db: Session, business_id: uuid.UUID, payload: PaymentCreate
) -> Payment:
    """Record a payment with the Payment Verification Guard (9D-5)."""
    inv = db.scalar(
        select(Invoice).where(Invoice.id == payload.invoice_id, Invoice.business_id == business_id)
    )
    if not inv:
        raise NotFoundError("Invoice not found.")

    if payload.reference:
        dup = db.scalar(
            select(Payment).where(
                Payment.business_id == business_id,
                Payment.reference == payload.reference,
            )
        )
        if dup:
            raise AppError("DUPLICATE_REFERENCE", "Payment reference has already been used.")

    # Cash is verified immediately; UPI/card stays unverified until webhook/API check
    ver_status = "verified" if payload.method == "cash" else "unverified"
    payment = Payment(
        business_id=business_id,
        invoice_id=inv.id,
        amount=round(payload.amount, 2),
        method=payload.method,
        reference=payload.reference,
        verification_status=ver_status,
    )
    db.add(payment)
    db.flush()

    if ver_status == "verified":
        inv.paid_amount = round(inv.paid_amount + payment.amount, 2)
        inv.status = "paid" if inv.paid_amount >= inv.total else "partial"
    else:
        db.add(
            PaymentCheck(
                business_id=business_id,
                payment_id=payment.id,
                provider_status="pending_verification",
            )
        )

    db.commit()
    db.refresh(payment)
    return payment


def verify_payment(
    db: Session,
    business_id: uuid.UUID,
    payment_id: uuid.UUID,
    payload: PaymentVerifyRequest,
) -> Payment:
    """Confirm or reject an unverified UPI/card payment."""
    payment = db.scalar(
        select(Payment).where(Payment.id == payment_id, Payment.business_id == business_id)
    )
    if not payment:
        raise NotFoundError("Payment not found.")
    if payment.verification_status == "verified":
        return payment

    payment.verification_status = payload.provider_status
    db.add(
        PaymentCheck(
            business_id=business_id,
            payment_id=payment.id,
            provider_status=payload.provider_status,
            verified_at=datetime.now(UTC) if payload.provider_status == "verified" else None,
            flagged_reason=payload.flagged_reason,
        )
    )

    if payload.provider_status == "verified":
        inv = db.scalar(select(Invoice).where(Invoice.id == payment.invoice_id))
        if inv:
            inv.paid_amount = round(inv.paid_amount + payment.amount, 2)
            inv.status = "paid" if inv.paid_amount >= inv.total else "partial"

    db.commit()
    db.refresh(payment)
    return payment


def close_day(
    db: Session, business_id: uuid.UUID, user_id: uuid.UUID, payload: DayCloseRequest
) -> DayClose:
    """Reconcile expected vs counted cash and lock the day (9D-6)."""
    existing = db.scalar(
        select(DayClose).where(
            DayClose.business_id == business_id,
            DayClose.date == payload.close_date,
        )
    )
    if existing:
        raise AppError("DAY_LOCKED", "This day is already closed and locked.")

    start_dt = datetime.combine(payload.close_date, datetime.min.time(), tzinfo=UTC)
    end_dt = datetime.combine(payload.close_date, datetime.max.time(), tzinfo=UTC)

    expected_cash = float(
        db.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0.0)).where(
                Payment.business_id == business_id,
                Payment.method == "cash",
                Payment.verification_status == "verified",
                Payment.date >= start_dt,
                Payment.date <= end_dt,
            )
        )
        or 0.0
    )
    variance = round(payload.counted_cash - expected_cash, 2)

    dc = DayClose(
        business_id=business_id,
        date=payload.close_date,
        expected_cash=round(expected_cash, 2),
        counted_cash=round(payload.counted_cash, 2),
        variance=variance,
        notes=payload.notes,
        closed_by=user_id,
    )
    db.add(dc)
    db.commit()
    db.refresh(dc)
    return dc
