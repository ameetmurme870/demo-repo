"""Inventory, multi-unit, supplier, and purchase order endpoints."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.models import Product, ProductUnit, PurchaseOrder, Supplier
from app.schemas.common import PaginatedResponse
from app.schemas.core import (
    POCreate,
    POOut,
    ProductCreate,
    ProductOut,
    ProductUnitCreate,
    StockAdjustRequest,
    SupplierCreate,
)
from app.services.inventory import (
    adjust_stock,
    create_purchase_order,
    get_dead_stock,
    get_expiring_soon,
    get_low_stock,
    receive_purchase_order,
)

router = APIRouter(tags=["inventory"])


@router.get("/products", response_model=PaginatedResponse[ProductOut])
def list_products(
    q: str | None = None,
    barcode: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProductOut]:
    """List or search products scoped to the caller's business."""
    stmt = select(Product).where(
        Product.business_id == user.business_id,
        Product.deleted_at.is_(None),
    )
    if barcode:
        stmt = stmt.where(Product.barcode == barcode)
    elif q:
        pattern = f"%{q}%"
        stmt = stmt.where(
            or_(Product.name.ilike(pattern), Product.sku.ilike(pattern))
        )

    total = int(db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
    rows = list(db.scalars(stmt.order_by(Product.name.asc()).limit(limit).offset(offset)).all())
    return PaginatedResponse(
        items=[ProductOut.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("/products", response_model=ProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Add a new product."""
    prod = Product(business_id=user.business_id, **payload.model_dump())
    db.add(prod)
    db.commit()
    db.refresh(prod)
    return ProductOut.model_validate(prod)


@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(
    product_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Get a single product by ID."""
    prod = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.business_id == user.business_id,
            Product.deleted_at.is_(None),
        )
    )
    if not prod:
        raise NotFoundError("Product not found.")
    return ProductOut.model_validate(prod)


@router.delete("/products/{product_id}")
def delete_product(
    product_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Soft-delete a product (moves to 30-day recycle bin)."""
    prod = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.business_id == user.business_id,
            Product.deleted_at.is_(None),
        )
    )
    if not prod:
        raise NotFoundError("Product not found.")
    prod.deleted_at = datetime.now(UTC)
    prod.is_active = False
    db.commit()
    return {"id": str(prod.id), "status": "deleted"}


@router.post("/products/{product_id}/units", status_code=201)
def add_product_unit(
    product_id: uuid.UUID,
    payload: ProductUnitCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Attach a secondary unit conversion (e.g. gram, carton) to a product."""
    prod = db.scalar(
        select(Product).where(Product.id == product_id, Product.business_id == user.business_id)
    )
    if not prod:
        raise NotFoundError("Product not found.")
    pu = ProductUnit(business_id=user.business_id, product_id=prod.id, **payload.model_dump())
    db.add(pu)
    db.commit()
    return {"id": str(pu.id), "unit_name": pu.unit_name}


@router.post("/products/{product_id}/stock", response_model=ProductOut)
def update_stock(
    product_id: uuid.UUID,
    payload: StockAdjustRequest,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> ProductOut:
    """Adjust stock quantity with movement audit."""
    prod = adjust_stock(db, user.business_id, product_id, payload.change_qty, payload.reason)
    return ProductOut.model_validate(prod)


@router.get("/products/alerts/low-stock", response_model=list[ProductOut])
def low_stock_alerts(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProductOut]:
    """List products at or below reorder point."""
    return [ProductOut.model_validate(p) for p in get_low_stock(db, user.business_id)]


@router.get("/products/alerts/expiring", response_model=list[ProductOut])
def expiring_alerts(
    days: int = Query(default=14, ge=1, le=90),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProductOut]:
    """List products expiring within `days`."""
    return [ProductOut.model_validate(p) for p in get_expiring_soon(db, user.business_id, days)]


@router.get("/products/alerts/dead-stock", response_model=list[ProductOut])
def dead_stock_alerts(
    days: int = Query(default=60, ge=7, le=365),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProductOut]:
    """List stocked products with zero sales in `days`."""
    return [ProductOut.model_validate(p) for p in get_dead_stock(db, user.business_id, days)]


@router.get("/suppliers")
def list_suppliers(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    """List suppliers for the caller's business."""
    rows = list(
        db.scalars(
            select(Supplier)
            .where(Supplier.business_id == user.business_id)
            .order_by(Supplier.name.asc())
        ).all()
    )
    return [
        {
            "id": str(s.id),
            "name": s.name,
            "phone": s.phone,
            "email": s.email,
            "lead_time_days": s.lead_time_days,
            "rating": s.rating,
        }
        for s in rows
    ]


@router.post("/suppliers", status_code=201)
def create_supplier(
    payload: SupplierCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Create a supplier."""
    sup = Supplier(business_id=user.business_id, **payload.model_dump())
    db.add(sup)
    db.commit()
    return {"id": str(sup.id), "name": sup.name}


@router.post("/purchase-orders", response_model=POOut, status_code=201)
def create_po(
    payload: POCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> POOut:
    """Create a draft purchase order."""
    po = create_purchase_order(db, user.business_id, payload)
    return POOut.model_validate(po)


@router.get("/purchase-orders", response_model=list[POOut])
def list_pos(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[POOut]:
    """List purchase orders for the business."""
    rows = list(
        db.scalars(
            select(PurchaseOrder)
            .where(PurchaseOrder.business_id == user.business_id)
            .order_by(PurchaseOrder.created_at.desc())
        ).all()
    )
    return [POOut.model_validate(r) for r in rows]


@router.post("/purchase-orders/{po_id}/receive", response_model=POOut)
def receive_po(
    po_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> POOut:
    """Receive a PO and update product stock."""
    po = receive_purchase_order(db, user.business_id, po_id)
    return POOut.model_validate(po)
