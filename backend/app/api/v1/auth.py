"""Auth, business onboarding (with business_type + starter catalog), and integrations."""

import json
import logging
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.errors import AppError, UnauthorizedError
from app.core.security import encrypt_value, hash_password, verify_password
from app.db.seed import seed_reference_data
from app.db.session import get_db
from app.deps import CurrentUser, get_current_user, require_roles
from app.models import (
    Business,
    CatalogTemplate,
    IntegrationStatus,
    Product,
    User,
)
from app.schemas.core import (
    AuthResponse,
    BusinessUpdateRequest,
    EmailSignupRequest,
    GoogleLoginRequest,
    IntegrationConnectRequest,
    IntegrationStatusOut,
    LoginRequest,
    OnboardRequest,
)
from app.services.demo_seed import seed_demo_business_data

router = APIRouter(tags=["auth"])


def _deterministic_ids(email: str) -> tuple[uuid.UUID, uuid.UUID]:
    """Generate stable UUIDs per normalized email so re-login keeps identical tenant IDs."""
    norm = email.strip().lower()
    return (
        uuid.uuid5(uuid.NAMESPACE_DNS, f"udyam-user:{norm}"),
        uuid.uuid5(uuid.NAMESPACE_DNS, f"udyam-biz:{norm}"),
    )


def _issue_token(user: User, business: Business) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user.id),
        "app_metadata": {"business_id": str(business.id), "role": user.role},
        "exp": datetime.now(UTC) + timedelta(hours=12),
    }
    secret = settings.supabase_jwt_secret or settings.jwt_secret
    return str(jwt.encode(payload, secret, algorithm="HS256"))


@router.post("/auth/onboard", response_model=AuthResponse, status_code=201)
def onboard_business(payload: OnboardRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Create a new business, owner user, and optional starter catalog for the chosen shop type."""
    if db.scalar(select(User.id).where(User.phone == payload.phone)):
        raise AppError("PHONE_EXISTS", "An account with this phone number already exists.")

    seed_reference_data(db)

    biz = Business(
        name=payload.business_name,
        type=payload.business_type,
        gstin=payload.gstin,
        upi_id=payload.upi_id,
        language=payload.language,
    )
    db.add(biz)
    db.flush()

    owner = User(
        business_id=biz.id,
        name=payload.owner_name,
        phone=payload.phone,
        role="owner",
        language=payload.language,
        password_hash=hash_password(payload.password),
    )
    db.add(owner)
    db.flush()

    if payload.apply_starter_catalog:
        templates = list(
            db.scalars(
                select(CatalogTemplate).where(
                    CatalogTemplate.business_type == payload.business_type
                )
            ).all()
        )
        for idx, tmpl in enumerate(templates, start=1):
            db.add(
                Product(
                    business_id=biz.id,
                    sku=f"{payload.business_type[:3].upper()}-{idx:03d}",
                    name=tmpl.name,
                    category=tmpl.category,
                    unit=tmpl.default_unit,
                    price=100.0,
                    cost_price=80.0,
                    gst_rate=tmpl.gst_rate,
                    hsn=tmpl.hsn,
                    stock_qty=10.0,
                )
            )

    db.commit()
    token = _issue_token(owner, biz)
    return AuthResponse(
        access_token=token,
        user_id=owner.id,
        business_id=biz.id,
        business_type=biz.type,
        role=owner.role,
        language=owner.language,
    )


def _sync_supabase_signup(email: str, password: str, name: str) -> None:
    """Register user in Supabase Auth when configured (non-fatal if email confirmation off)."""
    settings = get_settings()
    if settings.app_env == "test" or not settings.supabase_url or not settings.supabase_anon_key:
        return
    try:
        import httpx

        with httpx.Client(timeout=8.0) as client:
            client.post(
                f"{settings.supabase_url.rstrip('/')}/auth/v1/signup",
                headers={"apikey": settings.supabase_anon_key, "Content-Type": "application/json"},
                json={"email": email, "password": password, "data": {"name": name}},
            )
    except Exception as exc:
        logging.getLogger(__name__).warning("Supabase signup sync failed: %s", type(exc).__name__)


@router.post("/auth/signup", response_model=AuthResponse, status_code=201)
def email_signup(payload: EmailSignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Manual email + password signup creating owner, business, and Supabase Auth user."""
    if db.scalar(select(User.id).where(User.email == payload.email)):
        raise AppError("EMAIL_EXISTS", "An account with this email already exists.")

    _sync_supabase_signup(payload.email, payload.password, payload.owner_name)
    uid, bid = _deterministic_ids(payload.email)

    biz = Business(
        id=bid,
        name=payload.business_name,
        type=payload.business_type,
        language=payload.language,
    )
    db.add(biz)
    db.flush()

    owner = User(
        id=uid,
        business_id=biz.id,
        name=payload.owner_name,
        phone=f"+91{str(uuid.uuid4().int)[:10]}",
        email=payload.email,
        role="owner",
        language=payload.language,
        password_hash=hash_password(payload.password),
    )
    db.add(owner)
    db.commit()

    if payload.apply_starter_catalog:
        seed_demo_business_data(db, biz.id, biz.type)

    return AuthResponse(
        access_token=_issue_token(owner, biz),
        user_id=owner.id,
        business_id=biz.id,
        business_type=biz.type,
        role=owner.role,
        language=owner.language,
    )


@router.post("/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Authenticate an existing user by email or phone and password."""
    from sqlalchemy import or_

    ident = (payload.identifier or payload.phone or "").strip()
    if not ident:
        raise UnauthorizedError("Please enter your email or phone number.")

    user = db.scalar(select(User).where(or_(User.email == ident, User.phone == ident)))
    if not user and "@" in ident:
        settings = get_settings()
        if settings.app_env != "test" and settings.supabase_url and settings.supabase_anon_key:
            import httpx

            try:
                with httpx.Client(timeout=8.0) as client:
                    sb_res = client.post(
                        f"{settings.supabase_url.rstrip('/')}/auth/v1/token?grant_type=password",
                        headers={
                            "apikey": settings.supabase_anon_key,
                            "Content-Type": "application/json",
                        },
                        json={"email": ident, "password": payload.password},
                    )
                if sb_res.status_code == 200:
                    sb_data = sb_res.json()
                    meta = (sb_data.get("user") or {}).get("user_metadata") or {}
                    uid, bid = _deterministic_ids(ident)
                    biz = db.scalar(select(Business).where(Business.id == bid))
                    if not biz:
                        biz = Business(
                            id=bid,
                            name=f"{meta.get('name', 'My')} UDYAM Shop",
                            type="kirana",
                        )
                        db.add(biz)
                        db.flush()
                    user = User(
                        id=uid,
                        business_id=biz.id,
                        name=str(meta.get("name") or ident.split("@")[0]),
                        phone=f"+91{str(uuid.uuid4().int)[:10]}",
                        email=ident,
                        role="owner",
                        password_hash=hash_password(payload.password),
                    )
                    db.add(user)
                    db.commit()
                    return AuthResponse(
                        access_token=_issue_token(user, biz),
                        user_id=user.id,
                        business_id=biz.id,
                        business_type=biz.type,
                        role=user.role,
                        language=user.language,
                    )
            except Exception as exc:
                logging.getLogger(__name__).warning(
                    "Supabase login check failed: %s", type(exc).__name__
                )

    if not user or not user.password_hash or not verify_password(
        payload.password, user.password_hash
    ):
        raise UnauthorizedError("Invalid phone number or password.")

    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    if not biz:
        raise UnauthorizedError("Business account not found.")

    return AuthResponse(
        access_token=_issue_token(user, biz),
        user_id=user.id,
        business_id=biz.id,
        business_type=biz.type,
        role=user.role,
        language=user.language,
    )


@router.get("/auth/public-config")
def get_public_auth_config() -> dict[str, str]:
    """Return public Supabase URL and anon key (safe by design with RLS)."""
    settings = get_settings()
    return {
        "supabase_url": settings.supabase_url,
        "supabase_anon_key": settings.supabase_anon_key,
    }


@router.post("/auth/supabase-session", response_model=AuthResponse)
def exchange_supabase_oauth_session(
    payload: dict[str, str],
    db: Session = Depends(get_db),
) -> AuthResponse:
    """Verify a Supabase OAuth access_token via /auth/v1/user and issue app session."""
    import httpx

    settings = get_settings()
    sb_token = payload.get("supabase_access_token", "").strip()
    if not sb_token or not settings.supabase_url or not settings.supabase_anon_key:
        raise UnauthorizedError("Missing Supabase OAuth token or configuration.")

    with httpx.Client(timeout=8.0) as client:
        resp = client.get(
            f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "Authorization": f"Bearer {sb_token}",
                "apikey": settings.supabase_anon_key,
            },
        )
    if resp.status_code != 200:
        raise UnauthorizedError("Invalid Supabase OAuth session.")

    sb_user = resp.json()
    email = str(sb_user.get("email") or "").strip()
    if not email:
        raise UnauthorizedError("Google account did not return an email.")

    meta = sb_user.get("user_metadata") or {}
    name = str(meta.get("full_name") or meta.get("name") or email.split("@")[0])
    btype = payload.get("business_type", "kirana")
    bname = payload.get("business_name") or f"{name}'s Shop"
    lang = payload.get("language", "en")

    user = db.scalar(select(User).where(User.email == email))
    if user:
        biz = db.scalar(select(Business).where(Business.id == user.business_id))
        if biz:
            return AuthResponse(
                access_token=_issue_token(user, biz),
                user_id=user.id,
                business_id=biz.id,
                business_type=biz.type,
                role=user.role,
                language=user.language,
            )

    uid, bid = _deterministic_ids(email)
    biz = Business(id=bid, name=bname, type=btype, language=lang)
    db.add(biz)
    db.flush()
    user = User(
        id=uid,
        business_id=biz.id,
        name=name,
        phone=f"+91{str(uuid.uuid4().int)[:10]}",
        email=email,
        role="owner",
        language=lang,
    )
    db.add(user)
    db.commit()
    if payload.get("apply_starter_catalog") in (True, "true", "1"):
        seed_demo_business_data(db, biz.id, biz.type)
    return AuthResponse(
        access_token=_issue_token(user, biz),
        user_id=user.id,
        business_id=biz.id,
        business_type=biz.type,
        role=user.role,
        language=user.language,
    )


@router.post("/auth/google", response_model=AuthResponse)
def google_login(payload: GoogleLoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    """Sign in or onboard via Google account, preserving the owner's selected business type."""
    user = db.scalar(select(User).where(User.email == payload.email))
    if user:
        biz = db.scalar(select(Business).where(Business.id == user.business_id))
        if biz:
            return AuthResponse(
                access_token=_issue_token(user, biz),
                user_id=user.id,
                business_id=biz.id,
                business_type=biz.type,
                role=user.role,
                language=user.language,
            )

    uid, bid = _deterministic_ids(payload.email)
    biz = Business(
        id=bid,
        name=payload.business_name,
        type=payload.business_type,
        language=payload.language,
    )
    db.add(biz)
    db.flush()

    user = User(
        id=uid,
        business_id=biz.id,
        name=payload.name,
        phone=f"+91{str(uuid.uuid4().int)[:10]}",
        email=payload.email,
        role="owner",
        language=payload.language,
    )
    db.add(user)
    db.commit()
    if payload.apply_starter_catalog:
        seed_demo_business_data(db, biz.id, biz.type)
    return AuthResponse(
        access_token=_issue_token(user, biz),
        user_id=user.id,
        business_id=biz.id,
        business_type=biz.type,
        role=user.role,
        language=user.language,
    )


@router.put("/integrations/{name}", response_model=IntegrationStatusOut)
def connect_integration(
    name: str,
    payload: IntegrationConnectRequest,
    user: CurrentUser = Depends(require_roles("owner")),
    db: Session = Depends(get_db),
) -> IntegrationStatusOut:
    """Connect real WhatsApp, Razorpay, or Telegram credentials encrypted at rest."""
    allowed = {"whatsapp", "telegram", "razorpay", "smtp"}
    if name not in allowed:
        raise AppError("INVALID_INTEGRATION", f"Unsupported integration '{name}'.")

    encrypted = encrypt_value(json.dumps(payload.config))
    row = db.scalar(
        select(IntegrationStatus).where(
            IntegrationStatus.business_id == user.business_id,
            IntegrationStatus.name == name,
        )
    )
    detail_text = (
        f"Connected: {payload.config['phone_number']}"
        if payload.config.get("phone_number")
        else "Configured by owner"
    )
    if not row:
        row = IntegrationStatus(
            id=uuid.uuid4(),
            business_id=user.business_id,
            name=name,
            status="connected",
            detail=detail_text,
            encrypted_config=encrypted,
            last_checked_at=datetime.now(UTC),
        )
        db.add(row)
    else:
        row.status = "connected"
        row.detail = detail_text
        row.encrypted_config = encrypted
        row.last_checked_at = datetime.now(UTC)

    db.commit()
    db.refresh(row)
    return IntegrationStatusOut.model_validate(row)


@router.get("/integrations", response_model=list[IntegrationStatusOut])
def list_integrations(
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> list[IntegrationStatusOut]:
    """List integration statuses without exposing any encrypted credentials."""
    rows = list(
        db.scalars(
            select(IntegrationStatus).where(IntegrationStatus.business_id == user.business_id)
        ).all()
    )
    return [IntegrationStatusOut.model_validate(r) for r in rows]


@router.get("/business")
def get_business_profile(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Return current business profile and settings."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    if not biz:
        raise AppError("NOT_FOUND", "Business not found.", 404)
    return {
        "id": str(biz.id),
        "name": biz.name,
        "business_type": biz.type,
        "language": biz.language,
        "gstin": biz.gstin,
        "upi_id": biz.upi_id,
        "spend_limit": biz.spend_limit,
        "simple_mode": biz.simple_mode,
        "ai_paused": biz.ai_paused,
    }


@router.patch("/business")
def update_business_profile(
    payload: BusinessUpdateRequest,
    user: CurrentUser = Depends(require_roles("owner", "manager")),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    """Update business profile name, type, language, UPI ID, or limits."""
    biz = db.scalar(select(Business).where(Business.id == user.business_id))
    if not biz:
        raise AppError("NOT_FOUND", "Business not found.", 404)
    if payload.name is not None:
        biz.name = payload.name
    if payload.business_type is not None:
        biz.type = payload.business_type
    if payload.language is not None:
        biz.language = payload.language
    if payload.gstin is not None:
        biz.gstin = payload.gstin
    if payload.upi_id is not None:
        biz.upi_id = payload.upi_id
    if payload.spend_limit is not None:
        biz.spend_limit = payload.spend_limit
    if payload.simple_mode is not None:
        biz.simple_mode = payload.simple_mode
    db.commit()
    db.refresh(biz)
    return {
        "id": str(biz.id),
        "name": biz.name,
        "business_type": biz.type,
        "language": biz.language,
        "gstin": biz.gstin,
        "upi_id": biz.upi_id,
        "spend_limit": biz.spend_limit,
        "simple_mode": biz.simple_mode,
        "ai_paused": biz.ai_paused,
    }
