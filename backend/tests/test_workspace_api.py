"""Tests for workspace endpoints, static UI assets, and business profile updates."""

from fastapi.testclient import TestClient


def _signup(client: TestClient, email: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "StrongPass#2026",
            "owner_name": "Meera",
            "business_name": "Bharat Traders",
            "business_type": "kirana",
            "language": "en",
            "apply_starter_catalog": False,
        },
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_web_assets_and_avatars_served(client: TestClient) -> None:
    """Root UI shell, CSS, JS, and 3D avatars load properly and reject traversal."""
    assert client.get("/").status_code == 200
    assert client.get("/assets/styles.css").status_code == 200
    assert client.get("/assets/app.js").status_code == 200
    assert client.get("/avatars/male.jpg").status_code == 200
    assert client.get("/avatars/female.jpg").status_code == 200
    assert client.get("/avatars/../config.py").status_code == 404
    assert client.get("/assets/unknown.js").status_code == 404


def test_workspace_list_and_business_profile_endpoints(client: TestClient) -> None:
    """Suppliers, expenses, autonomy rules, and business settings work per tenant."""
    headers = _signup(client, "workspace@udyam.in")

    sup = client.post(
        "/api/v1/suppliers",
        headers=headers,
        json={"name": "Kaveri Distributors", "phone": "+919800112233"},
    )
    assert sup.status_code == 201
    assert len(client.get("/api/v1/suppliers", headers=headers).json()) == 1

    exp = client.post(
        "/api/v1/expenses",
        headers=headers,
        json={"category": "electricity", "amount": 1450.0, "notes": "Monthly bill"},
    )
    assert exp.status_code == 201
    exps = client.get("/api/v1/expenses", headers=headers).json()
    assert len(exps) == 1 and exps[0]["amount"] == 1450.0

    rule = client.post(
        "/api/v1/autonomy-rules",
        headers=headers,
        json={
            "action_type": "create_invoice_from_names",
            "auto_enabled": True,
            "limit_amount": 1500.0,
        },
    )
    assert rule.status_code == 200
    rules = client.get("/api/v1/autonomy-rules", headers=headers).json()
    assert len(rules) == 1 and rules[0]["action_type"] == "create_invoice_from_names"

    prof = client.get("/api/v1/business", headers=headers)
    assert prof.status_code == 200 and prof.json()["name"] == "Bharat Traders"

    upd = client.patch(
        "/api/v1/business",
        headers=headers,
        json={"name": "Bharat Stationery", "business_type": "boutique", "upi_id": "bharat@okaxis"},
    )
    assert upd.status_code == 200
    assert upd.json()["name"] == "Bharat Stationery"
    assert upd.json()["business_type"] == "boutique"
    assert upd.json()["upi_id"] == "bharat@okaxis"


def test_demo_seed_whatsapp_outbox_and_snapshot_rehydrate(client: TestClient) -> None:
    """Seed endpoint populates rich showcase data, WhatsApp reminders, and snapshot sync."""
    headers = _signup(client, "showcase@udyam.in")

    seed = client.post("/api/v1/workspace/seed-demo", headers=headers)
    assert seed.status_code == 200
    assert seed.json()["products"] >= 6
    assert seed.json()["customers"] >= 4
    assert seed.json()["invoices"] >= 4

    msgs = client.get("/api/v1/comms/messages", headers=headers)
    assert msgs.status_code == 200
    assert len(msgs.json()) >= 2

    rem = client.post("/api/v1/comms/ai-udhaar-reminders", headers=headers)
    assert rem.status_code == 200
    assert rem.json()["sent_count"] >= 1

    snap = client.get("/api/v1/workspace/snapshot", headers=headers)
    assert snap.status_code == 200
    assert len(snap.json()["products"]) >= 6

    reh = client.post("/api/v1/workspace/rehydrate", headers=headers, json=snap.json())
    assert reh.status_code == 200

