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
from app.models import Expense, Product, ProductAlias, Task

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
