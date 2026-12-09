"""FastAPI dependencies: authentication, tenant context, and role checks."""

import uuid
from collections.abc import Callable
from dataclasses import dataclass

from fastapi import Depends, Header
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import Business, User


@dataclass(frozen=True)
class CurrentUser:
    """Verified authenticated user context extracted from JWT."""

    user_id: uuid.UUID
    business_id: uuid.UUID
    role: str


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> CurrentUser:
    """Verify Bearer JWT and bind tenant claims to the DB session (for Postgres RLS)."""
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedError("Missing Bearer token.")
    token = authorization.removeprefix("Bearer ").strip()
    claims = decode_access_token(token)

    app_meta = claims.get("app_metadata") or {}
    sub = claims.get("sub")
    biz = app_meta.get("business_id") or claims.get("business_id")
    role = app_meta.get("role") or claims.get("role") or "cashier"

    if not sub or not biz:
        raise UnauthorizedError("Token missing required tenant claims.")

    try:
        user_id = uuid.UUID(str(sub))
        business_id = uuid.UUID(str(biz))
    except ValueError as exc:
        raise UnauthorizedError("Malformed user or business identifier.") from exc

    # Defense-in-depth: propagate JWT claims to Postgres session for RLS
    if db.bind and db.bind.dialect.name == "postgresql":
        claims_json = (
            f'{{"sub":"{user_id}","app_metadata":'
            f'{{"business_id":"{business_id}","role":"{role}"}}}}'
        )
        db.execute(
            text("SELECT set_config('request.jwt.claims', :claims, true)"),
            {"claims": claims_json},
        )
    elif db.bind and db.bind.dialect.name == "sqlite":
        _ensure_sqlite_tenant(db, user_id=user_id, business_id=business_id, role=str(role))

    return CurrentUser(user_id=user_id, business_id=business_id, role=str(role))


def _ensure_sqlite_tenant(
    db: Session,
    *,
    user_id: uuid.UUID,
    business_id: uuid.UUID,
    role: str,
) -> None:
    """Rehydrate Business and User rows on ephemeral SQLite instances (e.g., Vercel /tmp)."""
    changed = False
    if db.get(Business, business_id) is None:
        db.add(Business(id=business_id, name="UDYAM Shop", type="kirana"))
        changed = True
    if db.get(User, user_id) is None:
        db.add(
            User(
                id=user_id,
                business_id=business_id,
                name="Shop Owner",
                phone=f"u-{str(user_id)[:8]}",
                role=role,
            )
        )
        changed = True
    if changed:
        try:
            db.commit()
        except IntegrityError:
            db.rollback()


def require_roles(*allowed_roles: str) -> Callable[..., CurrentUser]:
    """Dependency factory enforcing server-side RBAC."""

    def _checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in allowed_roles:
            raise ForbiddenError("Your role cannot perform this action.")
        return user

    return _checker
