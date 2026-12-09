"""Phase 1 verification tests: health, schema, seed data, RBAC, and RLS coverage."""

import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.seed import STARTER_CATALOGS, seed_demo_business
from app.db.session import Base
from app.deps import CurrentUser, get_current_user, require_roles
from app.main import app
from app.models import Business, CatalogTemplate, Customer, Invoice, Product, Supplier


def _make_token(user_id: uuid.UUID, business_id: uuid.UUID, role: str) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user_id),
        "app_metadata": {"business_id": str(business_id), "role": role},
        "exp": datetime.now(UTC) + timedelta(minutes=15),
    }
    secret = settings.supabase_jwt_secret or settings.jwt_secret
    return jwt.encode(payload, secret, algorithm="HS256")


def test_health_endpoints(client: TestClient) -> None:
    """Health and dependency endpoints return 200 without leaking secrets."""
    r1 = client.get("/api/v1/health")
    assert r1.status_code == 200
    assert r1.json() == {"status": "ok"}
    assert "X-Request-ID" in r1.headers

    r2 = client.get("/api/v1/health/deps")
    assert r2.status_code == 200
    body = r2.json()
    assert body["status"] == "ok"
    assert body["dependencies"]["database"] == "connected"
    assert "secret" not in str(body).lower()


def test_seed_demo_business_and_planted_scenarios(db_session: Session) -> None:
    """Seeder populates 200 products, 100 customers, 5 suppliers, catalogs, and anomalies."""
    biz_id = seed_demo_business(db_session)
    assert (
        db_session.scalar(select(func.count(Product.id)).where(Product.business_id == biz_id))
        == 200
    )
    assert (
        db_session.scalar(select(func.count(Customer.id)).where(Customer.business_id == biz_id))
        == 100
    )
    assert (
        db_session.scalar(select(func.count(Supplier.id)).where(Supplier.business_id == biz_id))
        == 5
    )
    assert (
        db_session.scalar(select(func.count(Invoice.id)).where(Invoice.business_id == biz_id))
        == 180
    )

    # All 5 starter catalog types present
    types = set(db_session.scalars(select(CatalogTemplate.business_type).distinct()).all())
    assert types == set(STARTER_CATALOGS.keys())

    # Low stock and overdue scenarios exist
    low_stock_count = db_session.scalar(
        select(func.count(Product.id)).where(
            Product.business_id == biz_id, Product.stock_qty <= Product.reorder_point
        )
    )
    assert (low_stock_count or 0) >= 3

    overdue_count = db_session.scalar(
        select(func.count(Invoice.id)).where(
            Invoice.business_id == biz_id, Invoice.status == "overdue"
        )
    )
    assert (overdue_count or 0) >= 3


def test_rls_sql_covers_every_table() -> None:
    """Verify rls_policies.sql enables RLS on every tenant-owned table."""
    rls_path = Path(__file__).resolve().parents[1] / "app" / "db" / "rls_policies.sql"
    sql = rls_path.read_text(encoding="utf-8")

    # Every table in SQLAlchemy metadata must be referenced in rls_policies.sql
    for table_name in Base.metadata.tables:
        assert table_name in sql, f"Table '{table_name}' missing from rls_policies.sql"

    assert "current_business_id()" in sql
    assert "ENABLE ROW LEVEL SECURITY" in sql


def test_auth_anon_denial_and_rbac(client: TestClient) -> None:
    """Anonymous callers are rejected and cashier role cannot access owner-only routes."""

    @app.get("/api/v1/_test_owner_only")
    def _owner_only(user: CurrentUser = Depends(require_roles("owner"))) -> dict[str, str]:
        return {"business_id": str(user.business_id)}

    @app.get("/api/v1/_test_tenant")
    def _tenant_check(user: CurrentUser = Depends(get_current_user)) -> dict[str, str]:
        return {"business_id": str(user.business_id), "role": user.role}

    # Anon denied
    assert client.get("/api/v1/_test_tenant").status_code == 401

    biz_a = uuid.uuid4()
    biz_b = uuid.uuid4()
    cashier_token = _make_token(uuid.uuid4(), biz_a, "cashier")
    owner_b_token = _make_token(uuid.uuid4(), biz_b, "owner")

    # Cashier blocked from owner-only route
    r_cashier = client.get(
        "/api/v1/_test_owner_only", headers={"Authorization": f"Bearer {cashier_token}"}
    )
    assert r_cashier.status_code == 403

    # Owner B gets only Business B context (never Business A)
    r_owner_b = client.get(
        "/api/v1/_test_owner_only", headers={"Authorization": f"Bearer {owner_b_token}"}
    )
    assert r_owner_b.status_code == 200
    assert r_owner_b.json()["business_id"] == str(biz_b)


def test_tenant_isolation_query(db_session: Session) -> None:
    """Data created for Business A is never returned when querying for Business B."""
    biz_a = Business(name="Shop A", type="kirana")
    biz_b = Business(name="Shop B", type="pharmacy")
    db_session.add_all([biz_a, biz_b])
    db_session.flush()

    db_session.add(Product(business_id=biz_a.id, sku="A-1", name="Secret Item A", price=100.0))
    db_session.commit()

    biz_b_products = db_session.scalars(
        select(Product).where(Product.business_id == biz_b.id)
    ).all()
    assert biz_b_products == []
