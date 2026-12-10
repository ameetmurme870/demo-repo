"""Schemas for auth, business onboarding, integrations, products, customers, and POs."""

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import Field

from app.schemas.common import StrictSchema

BusinessType = Literal[
    "kirana",
    "pharmacy",
    "salon",
    "restaurant",
    "boutique",
    "electronics",
    "hardware",
    "stationery",
    "wholesale",
    "general",
]


class OnboardRequest(StrictSchema):
    """First-time business setup during login/onboarding."""

    owner_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=6, max_length=128)
    business_name: str = Field(min_length=2, max_length=160)
    business_type: BusinessType = "kirana"
    language: Literal["en", "hi", "kn", "ta"] = "en"
    gstin: str | None = Field(default=None, max_length=20)
    upi_id: str | None = Field(default=None, max_length=100)
    apply_starter_catalog: bool = True


class LoginRequest(StrictSchema):
    """Email or phone + password login."""

    identifier: str | None = Field(default=None, min_length=3, max_length=160)
    phone: str | None = Field(default=None, min_length=3, max_length=160)
    password: str = Field(min_length=6, max_length=128)


class EmailSignupRequest(StrictSchema):
    """Manual email + password signup with business setup."""

    email: str = Field(min_length=4, max_length=160)
    password: str = Field(min_length=6, max_length=128)
    owner_name: str = Field(default="Shop Owner", min_length=1, max_length=120)
    business_name: str = Field(default="My UDYAM Shop", min_length=1, max_length=160)
    business_type: BusinessType = "kirana"
    language: Literal["en", "hi", "kn", "ta"] = "en"
    apply_starter_catalog: bool = False


class GoogleLoginRequest(StrictSchema):
    """Google Sign-In payload (email/name + selected business type for first-time setup)."""

    email: str = Field(min_length=3, max_length=160)
    name: str = Field(default="Shop Owner", min_length=1, max_length=120)
    business_name: str = Field(default="My UDYAM Shop", min_length=1, max_length=160)
    business_type: BusinessType = "kirana"
    language: Literal["en", "hi", "kn", "ta"] = "en"
    apply_starter_catalog: bool = False


class AuthResponse(StrictSchema):
    """JWT + user/business context returned after login or onboarding."""

    access_token: str
    token_type: str = "bearer"  # noqa: S105
    user_id: uuid.UUID
    business_id: uuid.UUID
    business_type: str
    role: str
    language: str


class IntegrationConnectRequest(StrictSchema):
    """Connect real WhatsApp, Razorpay, or Telegram credentials per business."""

    config: dict[str, str]


class IntegrationStatusOut(StrictSchema):
    """Sanitized integration status (never returns raw secrets)."""

    name: str
    status: str
    detail: str | None = None
    last_checked_at: datetime


class ProductCreate(StrictSchema):
    """Create a product."""

    sku: str = Field(min_length=1, max_length=64)
    barcode: str | None = Field(default=None, max_length=64)
    name: str = Field(min_length=1, max_length=180)
    category: str = Field(default="General", max_length=80)
    unit: str = Field(default="pcs", max_length=24)
    price: float = Field(gt=0)
    cost_price: float = Field(default=0.0, ge=0)
    gst_rate: float = Field(default=0.0, ge=0, le=28)
    hsn: str | None = Field(default=None, max_length=16)
    stock_qty: float = Field(default=0.0, ge=0)
    reorder_point: float = Field(default=5.0, ge=0)
    reorder_qty: float = Field(default=20.0, ge=0)
    expiry_date: date | None = None
    supplier_id: uuid.UUID | None = None


class ProductUnitCreate(StrictSchema):
    """Add a multi-unit / wholesale conversion to a product."""

    unit_name: str = Field(min_length=1, max_length=32)
    factor_to_base: float = Field(gt=0)
    price_retail: float = Field(gt=0)
    price_wholesale: float | None = Field(default=None, gt=0)
    barcode: str | None = Field(default=None, max_length=64)


class ProductOut(StrictSchema):
    """Product response."""

    id: uuid.UUID
    sku: str
    barcode: str | None
    name: str
    category: str
    unit: str
    price: float
    cost_price: float
    gst_rate: float
    hsn: str | None
    stock_qty: float
    reorder_point: float
    reorder_qty: float
    expiry_date: date | None
    is_active: bool


class StockAdjustRequest(StrictSchema):
    """Manual stock adjustment."""

    change_qty: float
    reason: Literal["purchase", "return", "wastage", "adjustment"] = "adjustment"


class CustomerCreate(StrictSchema):
    """Create a customer (minimal fields)."""

    name: str = Field(min_length=1, max_length=120)
    phone: str = Field(min_length=8, max_length=20)
    email: str | None = None
    language: Literal["en", "hi", "kn", "ta"] = "en"
    credit_limit: float = Field(default=0.0, ge=0)
    consent_whatsapp: bool = False


class CustomerOut(StrictSchema):
    """Customer response."""

    id: uuid.UUID
    name: str
    phone: str
    language: str
    segment: str
    credit_limit: float
    trust_score: float
    consent_whatsapp: bool


class SupplierCreate(StrictSchema):
    """Create a supplier."""

    name: str = Field(min_length=1, max_length=140)
    phone: str = Field(min_length=8, max_length=20)
    email: str | None = None
    lead_time_days: int = Field(default=2, ge=0, le=90)


class POItemInput(StrictSchema):
    """Line item for a purchase order."""

    product_id: uuid.UUID
    qty: float = Field(gt=0)
    cost: float = Field(gt=0)


class POCreate(StrictSchema):
    """Create a draft purchase order."""

    supplier_id: uuid.UUID
    items: list[POItemInput] = Field(min_length=1)


class POOut(StrictSchema):
    """Purchase order response."""

    id: uuid.UUID
    supplier_id: uuid.UUID
    status: str
    total: float
    created_by: str
    created_at: datetime


class BusinessUpdateRequest(StrictSchema):
    """Update business profile settings."""

    name: str | None = Field(default=None, min_length=1, max_length=160)
    business_type: BusinessType | None = None
    language: Literal["en", "hi", "kn", "ta"] | None = None
    gstin: str | None = Field(default=None, max_length=20)
    upi_id: str | None = Field(default=None, max_length=100)
    spend_limit: float | None = Field(default=None, ge=0)
    simple_mode: bool | None = None
