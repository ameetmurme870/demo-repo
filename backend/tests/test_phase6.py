"""Phase 6 tests: analytics, money-leak detector, health score, safe SQL, GST, accountant link."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.seed import seed_demo_business
from app.services.analytics import compute_health_score, detect_money_leaks


def _onboard_owner(client: TestClient, phone: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/onboard",
        json={
            "owner_name": "Vikram Owner",
            "phone": phone,
            "password": "StrongPass#2026",
            "business_name": "Vikram Store",
            "business_type": "kirana",
            "language": "en",
            "apply_starter_catalog": True,
        },
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_leak_detector_catches_seeded_anomalies(db_session: Session) -> None:
    """Money-leak detector finds below-cost sale, odd discount, and stock mismatch."""
    biz_id = seed_demo_business(db_session)
    leaks = detect_money_leaks(db_session, biz_id)
    types = {f["type"] for f in leaks}
    assert "below_cost_sale" in types
    assert "unusual_discount" in types
    assert "stock_mismatch" in types

    health = compute_health_score(db_session, biz_id)
    assert 0 <= health["score"] <= 100
    assert len(health["fixes"]) >= 1


def test_safe_text_to_sql_blocks_injection_and_allows_select(client: TestClient) -> None:
    """Text-to-SQL rejects DROP/DELETE/non-whitelisted tables and allows scoped SELECT."""
    headers = _onboard_owner(client, "+919855550001")

    for bad_sql in [
        "DROP TABLE invoices",
        "DELETE FROM products WHERE business_id = :business_id",
        "SELECT * FROM users WHERE business_id = :business_id",
        "SELECT * FROM invoices",  # missing business_id filter
    ]:
        r = client.post("/api/v1/reports/ask", headers=headers, json={"sql": bad_sql})
        assert r.status_code == 403

    ok = client.post(
        "/api/v1/reports/ask",
        headers=headers,
        json={"sql": "SELECT name, price FROM products WHERE business_id = :business_id"},
    )
    assert ok.status_code == 200
    assert ok.json()["count"] == 10


def test_gst_csv_loan_pdf_and_accountant_link(client: TestClient) -> None:
    """GST CSV, Loan-Ready PDF, and revocable read-only accountant link work cleanly."""
    headers = _onboard_owner(client, "+919855550002")

    csv_res = client.get("/api/v1/reports/gst-csv", headers=headers)
    assert csv_res.status_code == 200
    assert "Invoice No,Date,Taxable Value" in csv_res.text

    pdf_res = client.get("/api/v1/reports/loan-ready-pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content.startswith(b"%PDF")

    link = client.post("/api/v1/accountant-links?expires_hours=24", headers=headers).json()
    portal = client.get(f"/api/v1/accountant/{link['token']}")
    assert portal.status_code == 200
    assert portal.json()["scope"] == "gst_sales"

    rev = client.post(f"/api/v1/accountant-links/{link['id']}/revoke", headers=headers)
    assert rev.status_code == 200
    assert client.get(f"/api/v1/accountant/{link['token']}").status_code == 401
