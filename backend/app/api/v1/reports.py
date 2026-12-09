"""Dashboard, reports, leak detector, health score, safe SQL ask, GST & accountant links."""

import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.models import AccountantLink
from app.services.analytics import (
    compute_health_score,
    create_accountant_link,
    detect_money_leaks,
    generate_gst_csv,
    generate_loan_ready_pdf,
    get_dashboard_summary,
    get_pnl_report,
    read_accountant_portal,
    safe_text_to_sql,
)

router = APIRouter(tags=["reports"])


class AskSqlRequest(BaseModel):
    sql: str = Field(min_length=6, max_length=1000)


@router.get("/dashboard/summary")
def dashboard_summary(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Home dashboard summary metrics."""
    return get_dashboard_summary(db, user.business_id)


@router.get("/reports/pnl")
def pnl_report(
    days: int = Query(default=30, ge=1, le=365),
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Profit & Loss summary (restricted from cashiers)."""
    return get_pnl_report(db, user.business_id, days=days)


@router.get("/reports/leaks")
def leaks_report(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """Money-leak detector findings."""
    return detect_money_leaks(db, user.business_id)


@router.get("/reports/health-score")
def health_score(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """0-100 Business Health Score."""
    return compute_health_score(db, user.business_id)


@router.post("/reports/ask")
def ask_data_sql(
    payload: AskSqlRequest,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Run a strictly validated SELECT-only query scoped to the business."""
    rows = safe_text_to_sql(db, user.business_id, payload.sql)
    return {"rows": rows, "count": len(rows)}


@router.get("/reports/gst-csv")
def export_gst_csv(
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> Response:
    """Download GSTR-1 style draft CSV."""
    csv_text = generate_gst_csv(db, user.business_id)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="UDYAM_GST_Summary.csv"'},
    )


@router.get("/reports/loan-ready-pdf")
def export_loan_pdf(
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> Response:
    """Download 12-month Loan-Ready Business Summary PDF."""
    pdf_bytes = generate_loan_ready_pdf(db, user.business_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="UDYAM_Loan_Summary.pdf"'},
    )


@router.post("/accountant-links", status_code=201)
def create_acc_link(
    expires_hours: int = Query(default=72, ge=1, le=720),
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Generate a read-only expiring accountant link."""
    return create_accountant_link(db, user.business_id, user.user_id, expires_hours)


@router.get("/accountant/{token}")
def read_acc_link(token: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    """Read-only accountant portal."""
    return read_accountant_portal(db, token)


@router.post("/accountant-links/{link_id}/revoke")
def revoke_acc_link(
    link_id: uuid.UUID,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Revoke an accountant link immediately."""
    link = db.scalar(
        select(AccountantLink).where(
            AccountantLink.id == link_id, AccountantLink.business_id == user.business_id
        )
    )
    if not link:
        raise NotFoundError("Accountant link not found.")
    link.revoked_at = datetime.now(UTC)
    db.commit()
    return {"id": str(link.id), "status": "revoked"}
