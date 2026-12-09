"""Inventory service: stock adjustments, alerts, and purchase orders."""

import uuid
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError, NotFoundError
from app.models import POItem, Product, PurchaseOrder, StockMovement, Supplier
from app.schemas.core import POCreate


def adjust_stock(
    db: Session,
    business_id: uuid.UUID,
    product_id: uuid.UUID,
    change_qty: float,
    reason: str,
    ref_id: uuid.UUID | None = None,
) -> Product:
    """Atomically adjust product stock and append a stock movement record."""
    product = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.business_id == business_id,
            Product.deleted_at.is_(None),
        )
    )
    if not product:
        raise NotFoundError("Product not found.")

    new_qty = round(product.stock_qty + change_qty, 4)
    if new_qty < 0:
        raise AppError("INSUFFICIENT_STOCK", f"Not enough stock for {product.name}.")

    product.stock_qty = new_qty
    db.add(
        StockMovement(
            business_id=business_id,
            product_id=product.id,
            change_qty=change_qty,
            reason=reason,
            ref_id=ref_id,
        )
    )
    db.commit()
    db.refresh(product)
    return product


def get_low_stock(db: Session, business_id: uuid.UUID) -> list[Product]:
    """Return active products at or below reorder point."""
    return list(
        db.scalars(
            select(Product)
            .where(
                Product.business_id == business_id,
                Product.is_active.is_(True),
                Product.deleted_at.is_(None),
                Product.stock_qty <= Product.reorder_point,
            )
            .order_by(Product.stock_qty.asc())
        ).all()
    )


def get_expiring_soon(db: Session, business_id: uuid.UUID, days: int = 14) -> list[Product]:
    """Return active products expiring within `days`."""
    cutoff = date.today() + timedelta(days=days)
    return list(
        db.scalars(
            select(Product)
            .where(
                Product.business_id == business_id,
                Product.is_active.is_(True),
                Product.deleted_at.is_(None),
                Product.expiry_date.is_not(None),
                Product.expiry_date <= cutoff,
            )
            .order_by(Product.expiry_date.asc())
        ).all()
    )


def get_dead_stock(db: Session, business_id: uuid.UUID, days: int = 60) -> list[Product]:
    """Return stocked products with no sale movement in the last `days`."""
    since = datetime.now(UTC) - timedelta(days=days)
    sold_ids = select(StockMovement.product_id).where(
        StockMovement.business_id == business_id,
        StockMovement.reason == "sale",
        StockMovement.timestamp >= since,
    )
    return list(
        db.scalars(
            select(Product).where(
                Product.business_id == business_id,
                Product.is_active.is_(True),
                Product.deleted_at.is_(None),
                Product.stock_qty > 0,
                Product.id.not_in(sold_ids),
            )
        ).all()
    )


def create_purchase_order(
    db: Session, business_id: uuid.UUID, payload: POCreate, created_by: str = "user"
) -> PurchaseOrder:
    """Create a draft purchase order for a supplier."""
    supplier = db.scalar(
        select(Supplier).where(
            Supplier.id == payload.supplier_id, Supplier.business_id == business_id
        )
    )
    if not supplier:
        raise NotFoundError("Supplier not found.")

    total = round(sum(item.qty * item.cost for item in payload.items), 2)
    po = PurchaseOrder(
        business_id=business_id,
        supplier_id=supplier.id,
        status="draft",
        total=total,
        created_by=created_by,
    )
    db.add(po)
    db.flush()

    for item in payload.items:
        db.add(
            POItem(
                business_id=business_id,
                po_id=po.id,
                product_id=item.product_id,
                qty=item.qty,
                cost=item.cost,
            )
        )
    db.commit()
    db.refresh(po)
    return po


def receive_purchase_order(
    db: Session, business_id: uuid.UUID, po_id: uuid.UUID
) -> PurchaseOrder:
    """Mark a purchase order received and increment stock atomically."""
    po = db.scalar(
        select(PurchaseOrder).where(
            PurchaseOrder.id == po_id, PurchaseOrder.business_id == business_id
        )
    )
    if not po:
        raise NotFoundError("Purchase order not found.")
    if po.status == "received":
        raise AppError("ALREADY_RECEIVED", "Purchase order is already received.")

    items = list(
        db.scalars(
            select(POItem).where(POItem.po_id == po.id, POItem.business_id == business_id)
        ).all()
    )
    for item in items:
        product = db.scalar(
            select(Product).where(
                Product.id == item.product_id, Product.business_id == business_id
            )
        )
        if product:
            product.stock_qty = round(product.stock_qty + item.qty, 4)
            product.cost_price = item.cost
            db.add(
                StockMovement(
                    business_id=business_id,
                    product_id=product.id,
                    change_qty=item.qty,
                    reason="purchase",
                    ref_id=po.id,
                )
            )
    po.status = "received"
    db.commit()
    db.refresh(po)
    return po
