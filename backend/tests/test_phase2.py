"""Phase 2 tests: onboarding, multi-unit billing, GST, PDF+QR, hold/return, payment guard."""

from datetime import date

from fastapi.testclient import TestClient


def _onboard_and_headers(client: TestClient, phone: str = "+919811112222") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/onboard",
        json={
            "owner_name": "Asha Devi",
            "phone": phone,
            "password": "StrongPass#2026",
            "business_name": "Asha Kirana",
            "business_type": "kirana",
            "language": "hi",
            "gstin": "29ABCDE1234F1Z5",
            "upi_id": "asha@okicici",
            "apply_starter_catalog": True,
        },
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_onboard_starter_catalog_login_and_integrations(client: TestClient) -> None:
    """Owner picks shop type on onboarding, gets starter catalog, logs in, connects WhatsApp."""
    headers = _onboard_and_headers(client, "+919811112201")

    # Starter catalog populated
    prods = client.get("/api/v1/products", headers=headers)
    assert prods.status_code == 200
    assert prods.json()["total"] == 10

    # Login works
    login_res = client.post(
        "/api/v1/auth/login",
        json={"phone": "+919811112201", "password": "StrongPass#2026"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["business_type"] == "kirana"

    # Connect real WhatsApp credentials (stored encrypted, never returned)
    conn = client.put(
        "/api/v1/integrations/whatsapp",
        headers=headers,
        json={"config": {"phone_number_id": "12345", "access_token": "secret-wa-token"}},
    )
    assert conn.status_code == 200
    assert "secret-wa-token" not in str(conn.json())
    assert conn.json()["status"] == "connected"


def test_multi_unit_billing_gst_idempotency_and_pdf(client: TestClient) -> None:
    """Sell 250g from a kg item, verify GST, idempotent retry, oversell block, and PDF."""
    headers = _onboard_and_headers(client, "+919811112202")

    p_res = client.post(
        "/api/v1/products",
        headers=headers,
        json={
            "sku": "RICE-1",
            "name": "Basmati Rice",
            "unit": "kg",
            "price": 100.0,
            "cost_price": 80.0,
            "gst_rate": 5.0,
            "stock_qty": 2.0,
            "reorder_point": 1.0,
        },
    )
    assert p_res.status_code == 201
    prod_id = p_res.json()["id"]

    # Add 250g unit (factor 0.25 of 1 kg)
    u_res = client.post(
        f"/api/v1/products/{prod_id}/units",
        headers=headers,
        json={"unit_name": "250g", "factor_to_base": 0.25, "price_retail": 28.0},
    )
    assert u_res.status_code == 201

    inv_payload = {
        "items": [{"product_id": prod_id, "qty": 2, "unit_name": "250g"}],
        "payment_method": "cash",
        "idempotency_key": "bill-idem-001",
    }
    inv1 = client.post("/api/v1/invoices", headers=headers, json=inv_payload)
    assert inv1.status_code == 201
    data = inv1.json()
    assert data["subtotal"] == 56.0
    assert data["tax"] == 2.8
    assert data["total"] == 58.8
    assert data["status"] == "paid"
    assert "upi://pay?" in data["payment_link"]

    # Idempotent retry returns same invoice without deducting stock again
    inv2 = client.post("/api/v1/invoices", headers=headers, json=inv_payload)
    assert inv2.status_code == 201
    assert inv2.json()["id"] == data["id"]

    # Stock should be 2.0 - (2 * 0.25) = 1.5 kg
    prod_after = client.get(f"/api/v1/products/{prod_id}", headers=headers).json()
    assert prod_after["stock_qty"] == 1.5

    # Overselling remaining 1.5 kg fails cleanly
    oversell = client.post(
        "/api/v1/invoices",
        headers=headers,
        json={
            "items": [{"product_id": prod_id, "qty": 2}],
            "payment_method": "cash",
            "idempotency_key": "bill-oversell-001",
        },
    )
    assert oversell.status_code == 400
    assert oversell.json()["code"] == "INSUFFICIENT_STOCK"

    # PDF renders valid PDF bytes
    pdf_res = client.get(f"/api/v1/invoices/{data['id']}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF")


def test_hold_resume_return_payment_guard_and_day_close(client: TestClient) -> None:
    """Test hold/resume, return+restock, UPI verification guard, and day-end close lock."""
    headers = _onboard_and_headers(client, "+919811112203")

    p_res = client.post(
        "/api/v1/products",
        headers=headers,
        json={
            "sku": "OIL-1",
            "name": "Sunflower Oil",
            "unit": "L",
            "price": 150.0,
            "stock_qty": 10.0,
        },
    )
    prod_id = p_res.json()["id"]

    # Hold & resume
    held = client.post(
        "/api/v1/bills/hold",
        headers=headers,
        json={"cart": {"items": [{"product_id": prod_id, "qty": 1}]}},
    )
    assert held.status_code == 201
    held_id = held.json()["id"]
    resumed = client.post(f"/api/v1/bills/held/{held_id}/resume", headers=headers)
    assert resumed.status_code == 200
    assert resumed.json()["cart"]["items"][0]["qty"] == 1

    # Create UPI invoice -> stays 'sent' until verified
    inv = client.post(
        "/api/v1/invoices",
        headers=headers,
        json={
            "items": [{"product_id": prod_id, "qty": 2}],
            "payment_method": "upi",
            "idempotency_key": "upi-bill-1",
        },
    )
    assert inv.status_code == 201
    inv_id = inv.json()["id"]
    assert inv.json()["status"] == "sent"

    # Payment Verification Guard: UPI starts unverified
    pay = client.post(
        "/api/v1/payments",
        headers=headers,
        json={"invoice_id": inv_id, "amount": 300.0, "method": "upi", "reference": "UTR12345"},
    )
    assert pay.status_code == 201
    assert pay.json()["verification_status"] == "unverified"
    assert client.get(f"/api/v1/invoices/{inv_id}", headers=headers).json()["status"] == "sent"

    # Duplicate UTR reference rejected
    dup = client.post(
        "/api/v1/payments",
        headers=headers,
        json={"invoice_id": inv_id, "amount": 300.0, "method": "upi", "reference": "UTR12345"},
    )
    assert dup.status_code == 400
    assert dup.json()["code"] == "DUPLICATE_REFERENCE"

    # Verify payment -> invoice becomes paid
    ver = client.post(
        f"/api/v1/payments/{pay.json()['id']}/verify",
        headers=headers,
        json={"provider_status": "verified"},
    )
    assert ver.status_code == 200
    assert ver.json()["verification_status"] == "verified"
    assert client.get(f"/api/v1/invoices/{inv_id}", headers=headers).json()["status"] == "paid"

    # Return 1 item with restock -> stock goes from 8.0 back to 9.0
    ret = client.post(
        f"/api/v1/invoices/{inv_id}/return",
        headers=headers,
        json={
            "items": [{"product_id": prod_id, "qty": 1, "restock": True}],
            "refund_method": "credit_note",
            "reason": "Customer bought extra",
        },
    )
    assert ret.status_code == 201
    assert ret.json()["amount"] == 150.0
    prod_after = client.get(f"/api/v1/products/{prod_id}", headers=headers).json()
    assert prod_after["stock_qty"] == 9.0

    # Day-end close + lock
    dc = client.post(
        "/api/v1/day-close",
        headers=headers,
        json={"close_date": date.today().isoformat(), "counted_cash": 0.0, "notes": "All UPI"},
    )
    assert dc.status_code == 201
    assert dc.json()["variance"] == 0.0

    dc_dup = client.post(
        "/api/v1/day-close",
        headers=headers,
        json={"close_date": date.today().isoformat(), "counted_cash": 0.0},
    )
    assert dc_dup.status_code == 400
    assert dc_dup.json()["code"] == "DAY_LOCKED"
