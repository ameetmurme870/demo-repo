"""Health and dependency status endpoints."""

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@router.get("/health/deps")
def dependency_health(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Check core dependencies without exposing any secrets."""
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "dependencies": {
            "database": "connected" if db_ok else "error",
            "database_backend": db.bind.dialect.name if db.bind else "unknown",
            "supabase_auth": "configured" if settings.supabase_url else "not_configured",
            "llm": (
                f"{settings.llm_provider}:"
                f"{'configured' if settings.llm_api_key else 'needs_key'}"
            ),
            "whatsapp": "configured"
            if (settings.whatsapp_access_token or settings.twilio_sid)
            else "needs_setup",
            "telegram": "configured" if settings.telegram_bot_token else "not_configured",
            "payments_razorpay": "configured" if settings.razorpay_key_id else "upi_qr_only",
            "redis": "configured" if settings.redis_url else "in_memory_fallback",
        },
    }
