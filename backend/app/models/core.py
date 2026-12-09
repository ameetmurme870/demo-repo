"""Core tenant, catalog, product, customer, and supplier models."""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Business(Base):
    """Tenant business entity."""

    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    type: Mapped[str] = mapped_column(String(40), default="kirana", nullable=False)
    gstin: Mapped[str | None] = mapped_column(String(20))
    address: Mapped[str | None] = mapped_column(Text)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    upi_id: Mapped[str | None] = mapped_column(String(100))
    spend_limit: Mapped[float] = mapped_column(Float, default=5000.0, nullable=False)
    quiet_start: Mapped[str] = mapped_column(String(5), default="21:00", nullable=False)
    quiet_end: Mapped[str] = mapped_column(String(5), default="08:00", nullable=False)
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    logo_url: Mapped[str | None] = mapped_column(Text)
    accent_color: Mapped[str] = mapped_column(String(16), default="#F5A623", nullable=False)
    simple_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ai_paused: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    benchmark_opt_in: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class User(Base):
    """User/staff account linked to Supabase Auth and a business."""

    __tablename__ = "users"
    __table_args__ = (Index("ix_users_business_phone", "business_id", "phone"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(160))
    role: Mapped[str] = mapped_column(String(20), default="owner", nullable=False)
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Customer(Base):
    """Business customer with consent and trust score."""

    __tablename__ = "customers"
    __table_args__ = (Index("ix_customers_biz_phone", "business_id", "phone"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(160))
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    segment: Mapped[str] = mapped_column(String(32), default="new", nullable=False)
    credit_limit: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    trust_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    consent_whatsapp: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Supplier(Base):
    """Product supplier."""

    __tablename__ = "suppliers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[str | None] = mapped_column(String(160))
    lead_time_days: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.0, nullable=False)


class Product(Base):
    """Sellable inventory item."""

    __tablename__ = "products"
    __table_args__ = (
        Index("ix_products_biz_sku", "business_id", "sku"),
        Index("ix_products_biz_barcode", "business_id", "barcode"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    sku: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    barcode: Mapped[str | None] = mapped_column(String(64), index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="General", nullable=False)
    unit: Mapped[str] = mapped_column(String(24), default="pcs", nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    cost_price: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    gst_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    hsn: Mapped[str | None] = mapped_column(String(16))
    stock_qty: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reorder_point: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)
    reorder_qty: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    expiry_date: Mapped[date | None] = mapped_column(Date, index=True)
    supplier_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("suppliers.id"))
    image_url: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ProductUnit(Base):
    """Multi-unit, loose, and wholesale conversion per product (9D-2)."""

    __tablename__ = "product_units"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("products.id"), index=True)
    unit_name: Mapped[str] = mapped_column(String(32), nullable=False)
    factor_to_base: Mapped[float] = mapped_column(Float, nullable=False)
    price_retail: Mapped[float] = mapped_column(Float, nullable=False)
    price_wholesale: Mapped[float | None] = mapped_column(Float)
    barcode: Mapped[str | None] = mapped_column(String(64), index=True)


class ProductAlias(Base):
    """Local language / slang alias for a product (9D-9)."""

    __tablename__ = "product_aliases"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("products.id"), index=True)
    alias: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    source: Mapped[str] = mapped_column(String(24), default="owner", nullable=False)
    uses: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class SupplierPrice(Base):
    """Historical/quoted supplier price per product."""

    __tablename__ = "supplier_prices"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("businesses.id"), index=True)
    supplier_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("suppliers.id"), index=True)
    product_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("products.id"), index=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class CatalogTemplate(Base):
    """Starter catalog items by business type (9D-1)."""

    __tablename__ = "catalog_templates"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    business_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    default_unit: Mapped[str] = mapped_column(String(24), nullable=False)
    gst_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    hsn: Mapped[str | None] = mapped_column(String(16))
    image_url: Mapped[str | None] = mapped_column(Text)
