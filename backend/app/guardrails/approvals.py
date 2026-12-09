"""Approval workflow, audit logging, reversible action undo, and adaptive autonomy."""

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError, ForbiddenError, NotFoundError
from app.deps import CurrentUser
from app.models import (
    AgentAction,
    AuditLog,
    AutonomyRule,
    Invoice,
    InvoiceItem,
    Product,
    StockMovement,
)
from app.tools import ToolContext, registry


def write_audit(
    db: Session,
    *,
    business_id: uuid.UUID,
    user_id: uuid.UUID | None,
    action: str,
    entity: str,
    entity_id: str,
    before_json: dict[str, Any] | None = None,
    after_json: dict[str, Any] | None = None,
) -> None:
    """Append an immutable audit log entry."""
    db.add(
        AuditLog(
            business_id=business_id,
            user_id=user_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            before_json=before_json,
            after_json=after_json,
        )
    )


def approve_action(
    db: Session,
    user: CurrentUser,
    action_id: uuid.UUID,
    edited_input: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Approve (optionally with edited params) and execute a pending agent action."""
    action = db.scalar(
        select(AgentAction).where(
            AgentAction.id == action_id, AgentAction.business_id == user.business_id
        )
    )
    if not action:
        raise NotFoundError("Approval item not found.")
    if action.status != "pending_approval":
        raise AppError("INVALID_STATE", f"Action is already '{action.status}'.")
    if action.expires_at and action.expires_at.replace(tzinfo=UTC) < datetime.now(UTC):
        action.status = "expired"
        db.commit()
        raise AppError("EXPIRED", "This approval request has expired.")

    raw_input = edited_input if edited_input is not None else action.input_json
    ctx = ToolContext(db=db, user=user, untrusted_source=False)
    tool_def, parsed_args = registry.validate_and_check(action.tool_name, raw_input, ctx)
    result = tool_def.handler(ctx, parsed_args)

    before = {"status": action.status, "input": action.input_json}
    action.input_json = parsed_args.model_dump(mode="json")
    action.output_json = result
    action.status = "approved"
    action.approved_by = user.user_id

    write_audit(
        db,
        business_id=user.business_id,
        user_id=user.user_id,
        action="approve_agent_action",
        entity="agent_actions",
        entity_id=str(action.id),
        before_json=before,
        after_json={"status": "approved", "output": result},
    )

    suggest_autonomy = False
    if tool_def.risk_level != "high":
        rule = db.scalar(
            select(AutonomyRule).where(
                AutonomyRule.business_id == user.business_id,
                AutonomyRule.action_type == action.tool_name,
                AutonomyRule.revoked_at.is_(None),
            )
        )
        if not rule:
            rule = AutonomyRule(
                business_id=user.business_id,
                action_type=action.tool_name,
                approvals_count=1,
            )
            db.add(rule)
        else:
            rule.approvals_count += 1
        if rule.approvals_count >= 3 and not rule.auto_enabled:
            suggest_autonomy = True

    db.commit()
    return {
        "action_id": str(action.id),
        "status": action.status,
        "output": result,
        "suggest_autonomy": suggest_autonomy,
    }


def reject_action(db: Session, user: CurrentUser, action_id: uuid.UUID) -> dict[str, str]:
    """Reject a pending agent action."""
    action = db.scalar(
        select(AgentAction).where(
            AgentAction.id == action_id, AgentAction.business_id == user.business_id
        )
    )
    if not action:
        raise NotFoundError("Approval item not found.")
    if action.status != "pending_approval":
        raise AppError("INVALID_STATE", f"Action is already '{action.status}'.")

    action.status = "rejected"
    action.approved_by = user.user_id
    write_audit(
        db,
        business_id=user.business_id,
        user_id=user.user_id,
        action="reject_agent_action",
        entity="agent_actions",
        entity_id=str(action.id),
    )
    db.commit()
    return {"action_id": str(action.id), "status": "rejected"}


def undo_action(db: Session, user: CurrentUser, action_id: uuid.UUID) -> dict[str, str]:
    """Reverse a reversible executed agent action (e.g. AI-created invoice)."""
    action = db.scalar(
        select(AgentAction).where(
            AgentAction.id == action_id, AgentAction.business_id == user.business_id
        )
    )
    if not action:
        raise NotFoundError("Agent action not found.")
    if action.status != "executed":
        raise AppError("NOT_UNDOABLE", "Only executed actions can be undone.")

    if action.tool_name == "create_invoice_from_names" and action.output_json:
        inv_id_str = action.output_json.get("invoice_id")
        if inv_id_str:
            inv = db.scalar(
                select(Invoice).where(
                    Invoice.id == uuid.UUID(inv_id_str),
                    Invoice.business_id == user.business_id,
                )
            )
            if inv and inv.status != "cancelled":
                items = list(
                    db.scalars(
                        select(InvoiceItem).where(InvoiceItem.invoice_id == inv.id)
                    ).all()
                )
                for item in items:
                    prod = db.scalar(select(Product).where(Product.id == item.product_id))
                    if prod:
                        prod.stock_qty = round(prod.stock_qty + item.qty, 4)
                        db.add(
                            StockMovement(
                                business_id=user.business_id,
                                product_id=prod.id,
                                change_qty=item.qty,
                                reason="return",
                                ref_id=inv.id,
                            )
                        )
                inv.status = "cancelled"
    else:
        raise AppError("NOT_UNDOABLE", f"Action '{action.tool_name}' is not reversible.")

    action.status = "undone"
    write_audit(
        db,
        business_id=user.business_id,
        user_id=user.user_id,
        action="undo_agent_action",
        entity="agent_actions",
        entity_id=str(action.id),
    )
    db.commit()
    return {"action_id": str(action.id), "status": "undone"}


def set_autonomy_rule(
    db: Session, user: CurrentUser, action_type: str, auto_enabled: bool, limit_amount: float
) -> AutonomyRule:
    """Enable or configure an autonomy rule — strictly forbids high-risk tools."""
    tool = registry.get(action_type)
    if not tool:
        raise NotFoundError(f"Unknown action type '{action_type}'.")
    if tool.risk_level == "high":
        raise ForbiddenError("High-risk actions can never be auto-approved.")

    rule = db.scalar(
        select(AutonomyRule).where(
            AutonomyRule.business_id == user.business_id,
            AutonomyRule.action_type == action_type,
            AutonomyRule.revoked_at.is_(None),
        )
    )
    if not rule:
        rule = AutonomyRule(
            business_id=user.business_id,
            action_type=action_type,
            auto_enabled=auto_enabled,
            limit_amount=limit_amount,
        )
        db.add(rule)
    else:
        rule.auto_enabled = auto_enabled
        rule.limit_amount = limit_amount

    db.commit()
    db.refresh(rule)
    return rule
