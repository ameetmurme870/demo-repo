"""Billing, PDF, hold/resume, returns, payment verification, and day-end close endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.models import HeldBill, Invoice, InvoiceItem
from app.schemas.billing import (
    DayCloseOut,
    DayCloseRequest,
    HeldBillOut,
    HoldBillRequest,
    InvoiceCreate,
    InvoiceItemOut,
    InvoiceOut,
    PaymentCreate,
    PaymentOut,
    PaymentVerifyRequest,
    ReturnCreate,
)
from app.schemas.common import PaginatedResponse
from app.services.billing import (
    close_day,
    create_invoice_atomic,
    generate_invoice_pdf,
    hold_bill,
    process_return,
    record_payment,
    resume_held_bill,
    verify_payment,
)

router = APIRouter(tags=["billing"])


def _to_invoice_out(inv: Invoice, items: list[InvoiceItem]) -> InvoiceOut:
    out = InvoiceOut.model_validate(inv)
    out.items = [InvoiceItemOut.model_validate(i) for i in items]
    return out


@router.post("/invoices", response_model=InvoiceOut, status_code=201)
def create_invoice(
    payload: InvoiceCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InvoiceOut:
    """Create an invoice atomically with GST, multi-unit conversion, and stock deduction."""
    inv, items = create_invoice_atomic(db, user.business_id, payload)
    return _to_invoice_out(inv, items)


@router.get("/invoices", response_model=PaginatedResponse[InvoiceOut])
def list_invoices(
    status: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[InvoiceOut]:
    """List invoices for the business."""
    stmt = select(Invoice).where(Invoice.business_id == user.business_id)
    if status:
        stmt = stmt.where(Invoice.status == status)
    total = int(db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
    rows = list(db.scalars(stmt.order_by(Invoice.date.desc()).limit(limit).offset(offset)).all())
    return PaginatedResponse(
        items=[InvoiceOut.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/invoices/{invoice_id}", response_model=InvoiceOut)
def get_invoice(
    invoice_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InvoiceOut:
    """Get a single invoice with line items."""
    inv = db.scalar(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.business_id == user.business_id)
    )
    if not inv:
        raise NotFoundError("Invoice not found.")
    items = list(db.scalars(select(InvoiceItem).where(InvoiceItem.invoice_id == inv.id)).all())
    return _to_invoice_out(inv, items)


@router.get("/invoices/{invoice_id}/pdf")
def get_invoice_pdf(
    invoice_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Download GST-ready invoice PDF with UPI QR code."""
    pdf_bytes = generate_invoice_pdf(db, user.business_id, invoice_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="UDYAM_Invoice_{invoice_id}.pdf"'},
    )


@router.post("/bills/hold", response_model=HeldBillOut, status_code=201)
def park_bill(
    payload: HoldBillRequest,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HeldBillOut:
    """Park an in-progress cart."""
    held = hold_bill(db, user.business_id, user.user_id, payload)
    return HeldBillOut.model_validate(held)


@router.get("/bills/held", response_model=list[HeldBillOut])
def list_held_bills(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[HeldBillOut]:
    """List parked bills."""
    rows = list(
        db.scalars(
            select(HeldBill)
            .where(HeldBill.business_id == user.business_id)
            .order_by(HeldBill.created_at.desc())
        ).all()
    )
    return [HeldBillOut.model_validate(r) for r in rows]


@router.post("/bills/held/{held_id}/resume")
def resume_bill(
    held_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Resume and remove a parked bill."""
    return resume_held_bill(db, user.business_id, held_id)


@router.post("/invoices/{invoice_id}/return", status_code=201)
def return_invoice_items(
    invoice_id: uuid.UUID,
    payload: ReturnCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Return items from an invoice, restock, and issue a credit note."""
    note = process_return(db, user.business_id, invoice_id, payload)
    return {"credit_note_id": str(note.id), "amount": note.amount, "reason": note.reason}


@router.post("/payments", response_model=PaymentOut, status_code=201)
def create_payment(
    payload: PaymentCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentOut:
    """Record a payment; UPI/card remains unverified until verified."""
    payment = record_payment(db, user.business_id, payload)
    return PaymentOut.model_validate(payment)


@router.post("/payments/{payment_id}/verify", response_model=PaymentOut)
def verify_payment_endpoint(
    payment_id: uuid.UUID,
    payload: PaymentVerifyRequest,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> PaymentOut:
    """Verify or reject a pending UPI/card payment."""
    payment = verify_payment(db, user.business_id, payment_id, payload)
    return PaymentOut.model_validate(payment)


@router.post("/day-close", response_model=DayCloseOut, status_code=201)
def day_close_endpoint(
    payload: DayCloseRequest,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> DayCloseOut:
    """Reconcile cash register and lock the day."""
    dc = close_day(db, user.business_id, user.user_id, payload)
    return DayCloseOut.model_validate(dc)
