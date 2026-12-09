"""Customer CRUD and outstanding dues endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user
from app.models import Customer, Invoice
from app.schemas.common import PaginatedResponse
from app.schemas.core import CustomerCreate, CustomerOut

router = APIRouter(tags=["customers"])


@router.get("/customers", response_model=PaginatedResponse[CustomerOut])
def list_customers(
    q: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[CustomerOut]:
    """Search or list customers scoped to the caller's business."""
    stmt = select(Customer).where(
        Customer.business_id == user.business_id,
        Customer.deleted_at.is_(None),
    )
    if q:
        pattern = f"%{q}%"
        stmt = stmt.where(or_(Customer.name.ilike(pattern), Customer.phone.ilike(pattern)))

    total = int(db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
    rows = list(db.scalars(stmt.order_by(Customer.name.asc()).limit(limit).offset(offset)).all())
    return PaginatedResponse(
        items=[CustomerOut.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("/customers", response_model=CustomerOut, status_code=201)
def create_customer(
    payload: CustomerCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CustomerOut:
    """Create a customer."""
    cust = Customer(business_id=user.business_id, **payload.model_dump())
    db.add(cust)
    db.commit()
    db.refresh(cust)
    return CustomerOut.model_validate(cust)


@router.get("/customers/{customer_id}/dues")
def get_customer_dues(
    customer_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Return total unpaid balance for a customer."""
    cust = db.scalar(
        select(Customer).where(
            Customer.id == customer_id, Customer.business_id == user.business_id
        )
    )
    if not cust:
        raise NotFoundError("Customer not found.")

    outstanding = float(
        db.scalar(
            select(func.coalesce(func.sum(Invoice.total - Invoice.paid_amount), 0.0)).where(
                Invoice.business_id == user.business_id,
                Invoice.customer_id == customer_id,
                Invoice.status.in_(["sent", "partial", "overdue"]),
            )
        )
        or 0.0
    )
    return {"customer_id": str(customer_id), "outstanding_amount": round(outstanding, 2)}
