"""Operations, tasks, expenses, briefing, weekly coach, and local alias endpoints."""

import uuid
from datetime import date as dt_date
from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError, NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.jobs.scheduler import (
    run_daily_briefing,
    run_promise_reminders,
    run_stock_watch,
    run_weekly_coach,
)
from app.models import (
    AutonomyRule,
    Business,
    Customer,
    Expense,
    IntegrationStatus,
    Product,
    ProductAlias,
    Supplier,
    Task,
)
from app.services.demo_seed import seed_demo_business_data

router = APIRouter(tags=["ops"])


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    due_date: datetime | None = None


class ExpenseCreate(BaseModel):
    category: str = Field(min_length=1, max_length=60)
    amount: float = Field(gt=0)
    date: dt_date | None = None
    notes: str | None = None


class AliasCreate(BaseModel):
    alias: str = Field(min_length=1, max_length=120)
    language: Literal["en", "hi", "kn", "ta"] = "hi"


@router.get("/tasks")
def list_tasks(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List business tasks."""
    rows = list(
        db.scalars(select(Task).where(Task.business_id == user.business_id)).all()
    )
    return [
        {
            "id": str(t.id),
            "title": t.title,
            "status": t.status,
            "created_by": t.created_by,
        }
        for t in rows
    ]


@router.post("/tasks", status_code=201)
def create_task(
    payload: TaskCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Create an operational task."""
    t = Task(business_id=user.business_id, **payload.model_dump())
    db.add(t)
    db.commit()
    return {"id": str(t.id), "title": t.title}


@router.get("/expenses")
def list_expenses(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List recorded business expenses."""
    rows = list(
        db.scalars(
            select(Expense)
            .where(Expense.business_id == user.business_id)
            .order_by(Expense.date.desc())
            .limit(100)
        ).all()
    )
    return [
        {
            "id": str(e.id),
            "category": e.category,
            "amount": e.amount,
            "date": e.date.isoformat(),
            "notes": e.notes,
        }
        for e in rows
    ]


@router.post("/expenses", status_code=201)
def create_expense(
    payload: ExpenseCreate,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Record a business expense."""
    exp = Expense(
        business_id=user.business_id,
        category=payload.category,
        amount=payload.amount,
        date=payload.date or dt_date.today(),
        notes=payload.notes,
    )
    db.add(exp)
    db.commit()
    return {"id": str(exp.id), "amount": exp.amount}


@router.get("/briefing")
def get_briefing(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Get today's AI briefing summary."""
    return run_daily_briefing(db, user.business_id)


@router.get("/weekly-coach")
def get_weekly_coach(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Get this week's 3-action coach tips."""
    return run_weekly_coach(db, user.business_id)


@router.post("/products/{product_id}/aliases", status_code=201)
def add_product_alias(
    product_id: uuid.UUID,
    payload: AliasCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Teach BizPilot a local/slang alias for a product (9D-9)."""
    prod = db.scalar(
        select(Product).where(Product.id == product_id, Product.business_id == user.business_id)
    )
    if not prod:
        raise NotFoundError("Product not found.")
    alias = ProductAlias(
        business_id=user.business_id,
        product_id=prod.id,
        alias=payload.alias,
        language=payload.language,
    )
    db.add(alias)
    db.commit()
    return {"id": str(alias.id), "alias": alias.alias}


@router.post("/jobs/run/{job_name}")
def trigger_job(
    job_name: str,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Manually trigger an idempotent proactive job."""
    if job_name == "stock_watch":
        return run_stock_watch(db, user.business_id)
    if job_name == "briefing":
        return run_daily_briefing(db, user.business_id)
    if job_name == "weekly_coach":
        return run_weekly_coach(db, user.business_id)
    if job_name == "promise_reminders":
        return {"tasks_created": run_promise_reminders(db, user.business_id)}
    raise AppError("UNKNOWN_JOB", f"Unknown job '{job_name}'.")


@router.post("/workspace/seed-demo")
def seed_demo_endpoint(
    force: bool = False,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    """Seed realistic sample products, customers, invoices, approvals, and alerts."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    btype = biz.type if biz else "kirana"
    return seed_demo_business_data(db, user.business_id, btype, force=force)


@router.get("/workspace/snapshot")
def export_workspace_snapshot(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Export current tenant workspace snapshot for Supabase / serverless state sync."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    prods = list(
        db.scalars(
            select(Product).where(
                Product.business_id == user.business_id,
                Product.deleted_at.is_(None),
            )
        ).all()
    )
    custs = list(
        db.scalars(
            select(Customer).where(
                Customer.business_id == user.business_id,
                Customer.deleted_at.is_(None),
            )
        ).all()
    )
    sups = list(db.scalars(select(Supplier).where(Supplier.business_id == user.business_id)).all())
    exps = list(db.scalars(select(Expense).where(Expense.business_id == user.business_id)).all())
    rules = list(
        db.scalars(
            select(AutonomyRule).where(
                AutonomyRule.business_id == user.business_id,
                AutonomyRule.revoked_at.is_(None),
            )
        ).all()
    )
    wa = db.scalar(
        select(IntegrationStatus).where(
            IntegrationStatus.business_id == user.business_id,
            IntegrationStatus.name == "whatsapp",
        )
    )
    return {
        "business": {
            "name": biz.name if biz else "UDYAM Shop",
            "business_type": biz.type if biz else "kirana",
            "language": biz.language if biz else "en",
            "upi_id": biz.upi_id if biz else None,
            "spend_limit": biz.spend_limit if biz else 5000.0,
        },
        "whatsapp_detail": wa.detail if wa else None,
        "products": [
            {
                "id": str(p.id),
                "sku": p.sku,
                "name": p.name,
                "category": p.category,
                "unit": p.unit,
                "price": p.price,
                "cost_price": p.cost_price,
                "gst_rate": p.gst_rate,
                "stock_qty": p.stock_qty,
                "reorder_point": p.reorder_point,
            }
            for p in prods
        ],
        "customers": [
            {
                "id": str(c.id),
                "name": c.name,
                "phone": c.phone,
                "credit_limit": c.credit_limit,
                "trust_score": c.trust_score,
                "consent_whatsapp": c.consent_whatsapp,
            }
            for c in custs
        ],
        "suppliers": [
            {
                "id": str(s.id),
                "name": s.name,
                "phone": s.phone,
                "lead_time_days": s.lead_time_days,
            }
            for s in sups
        ],
        "expenses": [
            {
                "id": str(e.id),
                "category": e.category,
                "amount": e.amount,
                "date": e.date.isoformat(),
                "notes": e.notes,
            }
            for e in exps
        ],
        "autonomy_rules": [
            {
                "id": str(r.id),
                "action_type": r.action_type,
                "auto_enabled": r.auto_enabled,
                "limit_amount": r.limit_amount,
            }
            for r in rules
        ],
    }


@router.post("/workspace/rehydrate")
def rehydrate_workspace_snapshot(
    payload: dict[str, Any],
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    """Restore missing tenant rows into ephemeral serverless storage from a saved snapshot."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    binfo = payload.get("business") or {}
    if biz and binfo:
        if binfo.get("name"):
            biz.name = str(binfo["name"])
        if binfo.get("business_type"):
            biz.type = str(binfo["business_type"])
        if binfo.get("language"):
            biz.language = str(binfo["language"])
        if binfo.get("upi_id"):
            biz.upi_id = str(binfo["upi_id"])

    restored = 0
    for p in payload.get("products") or []:
        pid = uuid.UUID(str(p["id"]))
        if not db.get(Product, pid):
            db.add(
                Product(
                    id=pid,
                    business_id=user.business_id,
                    sku=str(p.get("sku") or f"SKU-{str(pid)[:6]}"),
                    name=str(p["name"]),
                    category=str(p.get("category") or "General"),
                    unit=str(p.get("unit") or "pcs"),
                    price=float(p["price"]),
                    cost_price=float(p.get("cost_price") or 0.0),
                    gst_rate=float(p.get("gst_rate") or 0.0),
                    stock_qty=float(p.get("stock_qty") or 0.0),
                    reorder_point=float(p.get("reorder_point") or 5.0),
                )
            )
            restored += 1

    for c in payload.get("customers") or []:
        cid = uuid.UUID(str(c["id"]))
        if not db.get(Customer, cid):
            db.add(
                Customer(
                    id=cid,
                    business_id=user.business_id,
                    name=str(c["name"]),
                    phone=str(c["phone"]),
                    credit_limit=float(c.get("credit_limit") or 1000.0),
                    trust_score=float(c.get("trust_score") or 75.0),
                    consent_whatsapp=bool(c.get("consent_whatsapp", True)),
                )
            )
            restored += 1

    for s in payload.get("suppliers") or []:
        sid = uuid.UUID(str(s["id"]))
        if not db.get(Supplier, sid):
            db.add(
                Supplier(
                    id=sid,
                    business_id=user.business_id,
                    name=str(s["name"]),
                    phone=str(s["phone"]),
                    lead_time_days=int(s.get("lead_time_days") or 2),
                )
            )
            restored += 1

    for e in payload.get("expenses") or []:
        eid = uuid.UUID(str(e["id"]))
        if not db.get(Expense, eid):
            db.add(
                Expense(
                    id=eid,
                    business_id=user.business_id,
                    category=str(e["category"]),
                    amount=float(e["amount"]),
                    date=dt_date.fromisoformat(str(e["date"])),
                    notes=e.get("notes"),
                )
            )
            restored += 1

    wa_detail = payload.get("whatsapp_detail")
    if wa_detail and not db.scalar(
        select(IntegrationStatus).where(
            IntegrationStatus.business_id == user.business_id,
            IntegrationStatus.name == "whatsapp",
        )
    ):
        db.add(
            IntegrationStatus(
                business_id=user.business_id,
                name="whatsapp",
                status="connected",
                detail=str(wa_detail),
            )
        )
        restored += 1

    db.commit()
    return {"restored": restored}
