"""Idempotent proactive scheduled jobs: briefing, stock watch, weekly coach, promises."""

import uuid
from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    AgentAction,
    CoachTip,
    Invoice,
    Product,
    PromiseToPay,
    PurchaseOrder,
    Task,
)
from app.services.analytics import get_dashboard_summary
from app.services.inventory import get_expiring_soon, get_low_stock


def run_daily_briefing(db: Session, business_id: uuid.UUID) -> dict[str, Any]:
    """Generate today's 08:00 owner briefing summary (idempotent per day)."""
    summary = get_dashboard_summary(db, business_id)
    expiring = get_expiring_soon(db, business_id, 7)

    yesterday_start = (datetime.now(UTC) - timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    yesterday_end = yesterday_start + timedelta(days=1)
    yest_sales = float(
        db.scalar(
            select(func.coalesce(func.sum(Invoice.total), 0.0)).where(
                Invoice.business_id == business_id,
                Invoice.date >= yesterday_start,
                Invoice.date < yesterday_end,
                Invoice.status != "cancelled",
            )
        )
        or 0.0
    )

    text = (
        f"Yesterday's sales: Rs {yest_sales:.0f}. "
        f"Money to collect: Rs {summary['money_to_collect']:.0f}. "
        f"Low stock items: {summary['low_stock_count']}. "
        f"Expiring in 7 days: {len(expiring)}."
    )
    return {
        "date": date.today().isoformat(),
        "briefing": text,
        "yesterday_sales": round(yest_sales, 2),
        **summary,
    }


def run_stock_watch(db: Session, business_id: uuid.UUID) -> dict[str, Any]:
    """Check low-stock items and queue draft POs for owner approval (idempotent)."""
    low_items = get_low_stock(db, business_id)
    created_actions = 0

    by_supplier: dict[uuid.UUID | None, list[Product]] = {}
    for p in low_items:
        by_supplier.setdefault(p.supplier_id, []).append(p)

    for sup_id, prods in by_supplier.items():
        if not sup_id:
            continue
        # Idempotency: skip if a pending_approval or draft PO already exists for this supplier
        existing_po = db.scalar(
            select(PurchaseOrder).where(
                PurchaseOrder.business_id == business_id,
                PurchaseOrder.supplier_id == sup_id,
                PurchaseOrder.status.in_(["draft", "pending_approval"]),
            )
        )
        if existing_po:
            continue

        total = round(sum(p.reorder_qty * p.cost_price for p in prods), 2)
        po = PurchaseOrder(
            business_id=business_id,
            supplier_id=sup_id,
            status="pending_approval",
            total=total,
            created_by="agent",
        )
        db.add(po)
        db.flush()

        db.add(
            AgentAction(
                business_id=business_id,
                agent_name="inventory",
                tool_name="approve_purchase_order",
                input_json={"po_id": str(po.id), "items_count": len(prods), "total": total},
                status="pending_approval",
                confidence=0.92,
                reasoning=f"{len(prods)} items below reorder point.",
                expected_impact=f"Restocks {len(prods)} items (Rs {total:.0f}).",
                expires_at=datetime.now(UTC) + timedelta(hours=24),
            )
        )
        created_actions += 1

    db.commit()
    return {"low_stock_count": len(low_items), "draft_pos_queued": created_actions}


def run_weekly_coach(db: Session, business_id: uuid.UUID) -> dict[str, Any]:
    """Generate 3 specific Monday coach actions (9D-12, idempotent per ISO week)."""
    iso_week = date.today().strftime("%Y-W%W")
    existing = db.scalar(
        select(CoachTip).where(CoachTip.business_id == business_id, CoachTip.week == iso_week)
    )
    if existing:
        return {"week": iso_week, "tips": existing.tips_json}

    low = get_low_stock(db, business_id)
    exp = get_expiring_soon(db, business_id, 10)
    summary = get_dashboard_summary(db, business_id)

    tips = [
        {
            "title": f"Reorder {low[0].name} today" if low else "Review top-selling stock",
            "impact": "Prevent stock-out lost sales",
            "action": "open_inventory",
        },
        {
            "title": (
                f"Mark down {exp[0].name} by 20%"
                if exp
                else "Check slow-moving items for bundle offers"
            ),
            "impact": "Recover cash before expiry",
            "action": "open_expiring",
        },
        {
            "title": f"Follow up on Rs {summary['money_to_collect']:.0f} pending dues",
            "impact": "Improve weekly cash flow",
            "action": "send_reminders",
        },
    ]
    db.add(CoachTip(business_id=business_id, week=iso_week, tips_json=tips))
    db.commit()
    return {"week": iso_week, "tips": tips}


def run_promise_reminders(db: Session, business_id: uuid.UUID) -> int:
    """Create owner tasks for customer promises due today (idempotent)."""
    today = date.today()
    due_promises = list(
        db.scalars(
            select(PromiseToPay).where(
                PromiseToPay.business_id == business_id,
                PromiseToPay.promised_date <= today,
                PromiseToPay.status == "pending",
            )
        ).all()
    )
    created = 0
    for pr in due_promises:
        db.add(
            Task(
                business_id=business_id,
                title=f"Follow up on promised payment (Invoice {str(pr.invoice_id)[:8]})",
                created_by="agent",
            )
        )
        pr.status = "reminded"
        created += 1
    db.commit()
    return created
