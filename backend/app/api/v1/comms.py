"""Customer communication, loyalty, promises, supplier loop, self-order, and webhooks."""

import uuid
from datetime import date, time
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.models import Invoice, InvoiceItem, Product
from app.services.comms import (
    add_loyalty_stamp,
    answer_customer_query,
    parse_supplier_reply,
    record_promise,
    send_customer_message,
    verify_hmac_signature,
)

router = APIRouter(tags=["comms"])


class SendMessageInput(BaseModel):
    customer_id: uuid.UUID
    channel: Literal["whatsapp", "telegram", "email"] = "whatsapp"
    content: str = Field(min_length=1, max_length=2000)
    now_hhmm: str | None = None


class CustomerQueryInput(BaseModel):
    customer_id: uuid.UUID | None = None
    question: str = Field(min_length=1, max_length=1000)


class SupplierReplyInput(BaseModel):
    po_id: uuid.UUID
    reply_text: str = Field(min_length=1, max_length=2000)


class PromiseInput(BaseModel):
    customer_id: uuid.UUID
    invoice_id: uuid.UUID
    promised_date: date


class SelfOrderItem(BaseModel):
    product_id: uuid.UUID
    qty: float = Field(gt=0)


class SelfOrderInput(BaseModel):
    customer_id: uuid.UUID | None = None
    items: list[SelfOrderItem] = Field(min_length=1)


@router.post("/comms/send")
def send_message_endpoint(
    payload: SendMessageInput,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Send message after checking opt-in consent and quiet hours."""
    now_ov = None
    if payload.now_hhmm:
        hh, mm = (int(x) for x in payload.now_hhmm.split(":"))
        now_ov = time(hh, mm)
    msg = send_customer_message(
        db,
        business_id=user.business_id,
        customer_id=payload.customer_id,
        channel=payload.channel,
        content=payload.content,
        now_override=now_ov,
    )
    return {"id": str(msg.id), "status": msg.status}


@router.post("/comms/customer-query")
def customer_query_endpoint(
    payload: CustomerQueryInput,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Answer a customer question from live data with injection defence."""
    return answer_customer_query(
        db,
        business_id=user.business_id,
        customer_id=payload.customer_id,
        question=payload.question,
    )


@router.post("/comms/supplier-reply")
def supplier_reply_endpoint(
    payload: SupplierReplyInput,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Parse supplier quote reply and queue owner approval."""
    return parse_supplier_reply(
        db, business_id=user.business_id, po_id=payload.po_id, reply_text=payload.reply_text
    )


@router.post("/comms/promises", status_code=201)
def create_promise_endpoint(
    payload: PromiseInput,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Record promise-to-pay date."""
    p = record_promise(
        db,
        business_id=user.business_id,
        customer_id=payload.customer_id,
        invoice_id=payload.invoice_id,
        promised_date=payload.promised_date,
    )
    return {"id": str(p.id), "promised_date": p.promised_date.isoformat()}


@router.post("/comms/loyalty/{customer_id}/stamp")
def stamp_loyalty_endpoint(
    customer_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Add a loyalty stamp for a customer."""
    return add_loyalty_stamp(db, business_id=user.business_id, customer_id=customer_id)


@router.post("/catalog/{business_id}/order", status_code=201)
def customer_self_order(
    business_id: uuid.UUID,
    payload: SelfOrderInput,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Customer self-ordering creates a DRAFT invoice for owner confirmation (9D-15)."""
    subtotal = 0.0
    tax = 0.0
    inv = Invoice(
        business_id=business_id,
        invoice_no=f"DRAFT-{uuid.uuid4().hex[:6].upper()}",
        customer_id=payload.customer_id,
        status="draft",
        created_by="customer",
        idempotency_key=f"self-{uuid.uuid4().hex[:12]}",
    )
    db.add(inv)
    db.flush()

    for req in payload.items:
        prod = db.scalar(
            select(Product).where(Product.id == req.product_id, Product.business_id == business_id)
        )
        if not prod:
            continue
        line_sub = round(prod.price * req.qty, 2)
        line_tax = round(line_sub * (prod.gst_rate / 100.0), 2)
        subtotal += line_sub
        tax += line_tax
        db.add(
            InvoiceItem(
                business_id=business_id,
                invoice_id=inv.id,
                product_id=prod.id,
                qty=req.qty,
                unit_name=prod.unit,
                unit_price=prod.price,
                gst_rate=prod.gst_rate,
                line_total=round(line_sub + line_tax, 2),
            )
        )
    inv.subtotal = round(subtotal, 2)
    inv.tax = round(tax, 2)
    inv.total = round(subtotal + tax, 2)
    db.commit()
    return {"invoice_id": str(inv.id), "status": inv.status, "total": inv.total}


@router.post("/webhooks/whatsapp")
async def whatsapp_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
) -> dict[str, str]:
    """Signature-verified Meta WhatsApp webhook."""
    raw = await request.body()
    verify_hmac_signature(raw, x_hub_signature_256, get_settings().whatsapp_app_secret)
    return {"status": "accepted"}


@router.post("/webhooks/payments")
async def payments_webhook(
    request: Request,
    x_razorpay_signature: str | None = Header(default=None),
) -> dict[str, str]:
    """Signature-verified Razorpay payment webhook."""
    raw = await request.body()
    verify_hmac_signature(raw, x_razorpay_signature, get_settings().razorpay_webhook_secret)
    return {"status": "accepted"}
