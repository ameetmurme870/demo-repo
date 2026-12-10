"""Approvals inbox, undo, audit log, adaptive autonomy, and AI kill-switch endpoints."""

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, require_roles
from app.guardrails.approvals import (
    approve_action,
    reject_action,
    set_autonomy_rule,
    undo_action,
)
from app.models import AgentAction, AuditLog, AutonomyRule, Business

router = APIRouter(tags=["approvals"])


class AutonomyRuleInput(BaseModel):
    action_type: str
    auto_enabled: bool = True
    limit_amount: float = Field(default=1000.0, ge=0)


class AIPauseInput(BaseModel):
    paused: bool


@router.get("/agent/actions")
def list_agent_actions(
    status: str | None = Query(default=None),
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List agent actions (e.g. pending_approval) for the approvals inbox."""
    stmt = select(AgentAction).where(AgentAction.business_id == user.business_id)
    if status:
        stmt = stmt.where(AgentAction.status == status)
    rows = list(
        db.scalars(stmt.order_by(AgentAction.created_at.desc()).limit(50)).all()
    )
    return [
        {
            "id": str(r.id),
            "tool_name": r.tool_name,
            "status": r.status,
            "confidence": r.confidence,
            "reasoning": r.reasoning,
            "expected_impact": r.expected_impact,
            "input_json": r.input_json,
            "output_json": r.output_json,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/agent/actions/{action_id}/approve")
def approve_agent_action(
    action_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Approve and execute a pending action."""
    return approve_action(db, user, action_id)


@router.put("/agent/actions/{action_id}")
def edit_and_approve_agent_action(
    action_id: uuid.UUID,
    edited_input: dict[str, Any],
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Edit parameters and approve a pending action."""
    return approve_action(db, user, action_id, edited_input=edited_input)


@router.post("/agent/actions/{action_id}/reject")
def reject_agent_action(
    action_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Reject a pending action."""
    return reject_action(db, user, action_id)


@router.post("/agent/actions/{action_id}/undo")
def undo_agent_action(
    action_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Undo a reversible executed AI action."""
    return undo_action(db, user, action_id)


@router.get("/audit-log")
def get_audit_log(
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """Owner-only tamper-evident audit log."""
    rows = list(
        db.scalars(
            select(AuditLog)
            .where(AuditLog.business_id == user.business_id)
            .order_by(AuditLog.timestamp.desc())
            .limit(100)
        ).all()
    )
    return [
        {
            "id": str(r.id),
            "action": r.action,
            "entity": r.entity,
            "entity_id": r.entity_id,
            "timestamp": r.timestamp.isoformat(),
        }
        for r in rows
    ]


@router.get("/autonomy-rules")
def list_autonomy_rules(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List configured AI autonomy rules for the business."""
    rows = list(
        db.scalars(
            select(AutonomyRule)
            .where(AutonomyRule.business_id == user.business_id)
            .order_by(AutonomyRule.action_type.asc())
        ).all()
    )
    return [
        {
            "id": str(r.id),
            "action_type": r.action_type,
            "auto_enabled": r.auto_enabled,
            "limit_amount": r.limit_amount,
            "revoked_at": r.revoked_at.isoformat() if r.revoked_at else None,
        }
        for r in rows
    ]


@router.post("/autonomy-rules")
def upsert_autonomy_rule(
    payload: AutonomyRuleInput,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Create or update an adaptive autonomy rule (low/medium risk only)."""
    rule = set_autonomy_rule(
        db, user, payload.action_type, payload.auto_enabled, payload.limit_amount
    )
    return {"id": str(rule.id), "action_type": rule.action_type, "auto_enabled": rule.auto_enabled}


@router.post("/autonomy-rules/{rule_id}/revoke")
def revoke_autonomy_rule(
    rule_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Revoke an autonomy rule immediately."""
    rule = db.scalar(
        select(AutonomyRule).where(
            AutonomyRule.id == rule_id, AutonomyRule.business_id == user.business_id
        )
    )
    if not rule:
        raise NotFoundError("Autonomy rule not found.")
    rule.auto_enabled = False
    rule.revoked_at = datetime.now(UTC)
    db.commit()
    return {"id": str(rule.id), "status": "revoked"}


@router.post("/settings/ai-pause")
def toggle_ai_pause(
    payload: AIPauseInput,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    """Owner kill switch to pause or resume the AI assistant."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    if not biz:
        raise NotFoundError("Business not found.")
    biz.ai_paused = payload.paused
    db.commit()
    return {"ai_paused": biz.ai_paused}
