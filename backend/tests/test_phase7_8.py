"""Phase 7 & 8 tests: idempotent jobs, briefing, weekly coach, aliases, specialists."""

import uuid

from fastapi.testclient import TestClient

from app.agents.specialists import get_specialist_tools
from app.deps import CurrentUser
from app.tools import ToolContext
from app.tools.core_tools import (
    BillItemNameInput,
    CreateInvoiceFromNamesArgs,
    _create_invoice_from_names,
)


def _onboard_owner(client: TestClient, phone: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/onboard",
        json={
            "owner_name": "Arjun Owner",
            "phone": phone,
            "password": "StrongPass#2026",
            "business_name": "Arjun Store",
            "business_type": "kirana",
            "language": "hi",
            "apply_starter_catalog": True,
        },
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_stock_watch_idempotency_briefing_and_coach(client: TestClient) -> None:
    """Stock watch queues PO approval once (idempotent), briefing and coach work."""
    headers = _onboard_owner(client, "+919866660001")

    sup = client.post(
        "/api/v1/suppliers",
        headers=headers,
        json={"name": "Metro Supply", "phone": "+919811100022"},
    ).json()
    client.post(
        "/api/v1/products",
        headers=headers,
        json={
            "sku": "LOW-1",
            "name": "Low Milk",
            "unit": "pkt",
            "price": 30.0,
            "cost_price": 24.0,
            "stock_qty": 2.0,
            "reorder_point": 5.0,
            "reorder_qty": 40.0,
            "supplier_id": sup["id"],
        },
    )

    run1 = client.post("/api/v1/jobs/run/stock_watch", headers=headers)
    assert run1.status_code == 200
    assert run1.json()["draft_pos_queued"] == 1

    # Second run is idempotent: 0 duplicate POs created
    run2 = client.post("/api/v1/jobs/run/stock_watch", headers=headers)
    assert run2.status_code == 200
    assert run2.json()["draft_pos_queued"] == 0

    brief = client.get("/api/v1/briefing", headers=headers)
    assert brief.status_code == 200
    assert "Low stock items: 1" in brief.json()["briefing"]

    coach = client.get("/api/v1/weekly-coach", headers=headers)
    assert coach.status_code == 200
    assert len(coach.json()["tips"]) == 3


def test_local_alias_billing_tasks_expenses_and_specialists(
    client: TestClient, db_session: object
) -> None:
    """Local alias ('cheeni' -> Refined Sugar) resolves in billing; tasks & expenses work."""
    headers = _onboard_owner(client, "+919866660002")

    sugar = client.get("/api/v1/products?q=Sugar", headers=headers).json()["items"][0]
    al = client.post(
        f"/api/v1/products/{sugar['id']}/aliases",
        headers=headers,
        json={"alias": "cheeni", "language": "hi"},
    )
    assert al.status_code == 201

    # Bill using local alias "cheeni"
    from sqlalchemy.orm import Session

    assert isinstance(db_session, Session)
    biz_id = uuid.UUID(
        client.get("/api/v1/products", headers=headers).json()["items"][0]["id"]
    )
    _ = biz_id
    # Resolve business_id from onboarded user via JWT
    import jwt

    token = headers["Authorization"].removeprefix("Bearer ")
    claims = jwt.decode(token, options={"verify_signature": False})
    user = CurrentUser(
        user_id=uuid.UUID(claims["sub"]),
        business_id=uuid.UUID(claims["app_metadata"]["business_id"]),
        role="owner",
    )
    res = _create_invoice_from_names(
        ToolContext(db=db_session, user=user),
        CreateInvoiceFromNamesArgs(items=[BillItemNameInput(product_name="cheeni", qty=2)]),
    )
    assert "invoice_id" in res

    # Tasks & expenses
    assert (
        client.post("/api/v1/tasks", headers=headers, json={"title": "Count shelf"}).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/expenses", headers=headers, json={"category": "Rent", "amount": 5000}
        ).status_code
        == 201
    )

    # Specialist tool restriction check
    assert get_specialist_tools("billing") == ("create_invoice_from_names",)
    assert "broadcast_payment_reminders" not in get_specialist_tools("inventory")
