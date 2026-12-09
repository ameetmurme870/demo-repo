"""Schemas for invoices, multi-unit billing, hold/resume, returns, payments, and day-end close."""

import uuid
from datetime import date, datetime
from typing import Any, Literal

from pydantic import Field

from app.schemas.common import StrictSchema


class InvoiceItemInput(StrictSchema):
    """Single item in an invoice request."""

    product_id: uuid.UUID
    qty: float = Field(gt=0)
    unit_name: str | None = Field(default=None, max_length=32)
    unit_price: float | None = Field(default=None, gt=0)
    wholesale: bool = False


class InvoiceCreate(StrictSchema):
    """Create an invoice atomically with stock deduction."""

    customer_id: uuid.UUID | None = None
    items: list[InvoiceItemInput] = Field(min_length=1)
    discount: float = Field(default=0.0, ge=0)
    payment_method: Literal["cash", "upi", "card", "credit"] = "cash"
    paid_amount: float | None = Field(default=None, ge=0)
    idempotency_key: str = Field(min_length=4, max_length=80)
    allow_negative_stock: bool = False


class InvoiceItemOut(StrictSchema):
    """Invoice line item response."""

    id: uuid.UUID
    product_id: uuid.UUID
    qty: float
    unit_name: str
    unit_price: float
    gst_rate: float
    line_total: float


class InvoiceOut(StrictSchema):
    """Invoice response."""

    id: uuid.UUID
    invoice_no: str
    customer_id: uuid.UUID | None
    date: datetime
    subtotal: float
    tax: float
    discount: float
    total: float
    paid_amount: float
    status: str
    payment_link: str | None
    items: list[InvoiceItemOut] = Field(default_factory=list)


class HoldBillRequest(StrictSchema):
    """Park a cart to serve the next customer."""

    customer_id: uuid.UUID | None = None
    cart: dict[str, Any]


class HeldBillOut(StrictSchema):
    """Parked bill response."""

    id: uuid.UUID
    customer_id: uuid.UUID | None
    cart_json: dict[str, Any]
    created_at: datetime


class ReturnItemInput(StrictSchema):
    """Item being returned from an invoice."""

    product_id: uuid.UUID
    qty: float = Field(gt=0)
    restock: bool = True


class ReturnCreate(StrictSchema):
    """Create a product return and credit note."""

    items: list[ReturnItemInput] = Field(min_length=1)
    refund_method: Literal["credit_note", "cash", "upi"] = "credit_note"
    reason: str = Field(min_length=2, max_length=300)


class PaymentCreate(StrictSchema):
    """Record a payment against an invoice."""

    invoice_id: uuid.UUID
    amount: float = Field(gt=0)
    method: Literal["cash", "upi", "card"] = "cash"
    reference: str | None = Field(default=None, max_length=120)


class PaymentOut(StrictSchema):
    """Payment response with verification guard status."""

    id: uuid.UUID
    invoice_id: uuid.UUID
    amount: float
    method: str
    reference: str | None
    verification_status: str
    date: datetime


class PaymentVerifyRequest(StrictSchema):
    """Verify or flag a pending UPI/card payment."""

    provider_status: Literal["verified", "rejected"] = "verified"
    flagged_reason: str | None = None


class DayCloseRequest(StrictSchema):
    """End-of-day cash reconciliation & lock."""

    close_date: date
    counted_cash: float = Field(ge=0)
    notes: str | None = Field(default=None, max_length=500)


class DayCloseOut(StrictSchema):
    """Day-end close result."""

    id: uuid.UUID
    date: date
    expected_cash: float
    counted_cash: float
    variance: float
    notes: str | None
    locked_at: datetime
