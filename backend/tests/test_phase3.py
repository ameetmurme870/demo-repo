"""Phase 3 tests: LLM interface, tool registry, agent loop, /chat SSE, and media safety."""

import os

from fastapi.testclient import TestClient


def _onboard_owner(client: TestClient, phone: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/onboard",
        json={
            "owner_name": "Ramesh Owner",
            "phone": phone,
            "password": "StrongPass#2026",
            "business_name": "Ramesh Mart",
            "business_type": "kirana",
            "language": "en",
            "apply_starter_catalog": True,
        },
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_chat_bill_scenario_and_stock_deduction(
    client: TestClient, monkeypatch: object
) -> None:
    """Scenario (a): 'Bill Ramesh 5 kg rice and 2 oil' creates invoice & deducts stock via SSE."""
    monkeypatch.setenv("LLM_PROVIDER", "mock")  # type: ignore[attr-defined]
    from app.config import get_settings

    get_settings.cache_clear()

    headers = _onboard_owner(client, "+919822220001")

    # Add customer Ramesh
    c_res = client.post(
        "/api/v1/customers",
        headers=headers,
        json={"name": "Ramesh", "phone": "+919988776655", "consent_whatsapp": True},
    )
    assert c_res.status_code == 201

    res = client.post(
        "/api/v1/chat",
        headers=headers,
        data={"message": "Bill Ramesh 5 kg rice and 2 oil"},
    )
    assert res.status_code == 200
    assert "text/event-stream" in res.headers["content-type"]
    body = res.text
    assert "event: step" in body
    assert "create_invoice_from_names" in body
    assert "event: answer" in body

    # Stock deducted: starter catalog had 10.0 kg Basmati Rice -> now 5.0
    prods = client.get("/api/v1/products?q=Basmati", headers=headers).json()["items"]
    assert prods[0]["stock_qty"] == 5.0

    # History persisted
    hist = client.get("/api/v1/chat/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) == 2
    get_settings.cache_clear()


def test_chat_stock_check_and_high_risk_approval_gate(
    client: TestClient, monkeypatch: object
) -> None:
    """Scenario (e) live stock check & high-risk broadcast reminder triggers approval gate."""
    monkeypatch.setenv("LLM_PROVIDER", "mock")  # type: ignore[attr-defined]
    from app.config import get_settings

    get_settings.cache_clear()

    headers = _onboard_owner(client, "+919822220002")

    stock_res = client.post(
        "/api/v1/chat",
        headers=headers,
        data={"message": "Is Basmati Rice available?"},
    )
    assert stock_res.status_code == 200
    assert "Basmati Rice" in stock_res.text

    rem_res = client.post(
        "/api/v1/chat",
        headers=headers,
        data={"message": "Remind everyone with unpaid bills"},
    )
    assert rem_res.status_code == 200
    assert "event: approval_required" in rem_res.text
    assert "broadcast_payment_reminders" in rem_res.text
    get_settings.cache_clear()


def test_chat_media_validation_and_untrusted_upload(
    client: TestClient, monkeypatch: object
) -> None:
    """Reject dangerous file uploads and allow valid bill image."""
    monkeypatch.setenv("LLM_PROVIDER", "mock")  # type: ignore[attr-defined]
    from app.config import get_settings

    get_settings.cache_clear()

    headers = _onboard_owner(client, "+919822220003")

    bad = client.post(
        "/api/v1/chat",
        headers=headers,
        data={"message": "Check this"},
        files={"file": ("evil.exe", b"MZ...", "application/x-msdownload")},
    )
    assert bad.status_code == 400
    assert bad.json()["code"] == "INVALID_MEDIA"

    good = client.post(
        "/api/v1/chat",
        headers=headers,
        data={"message": "Check rice from photo"},
        files={"file": ("bill.jpg", b"\xff\xd8\xff\xe0test", "image/jpeg")},
    )
    assert good.status_code == 200
    assert "event: answer" in good.text
    os.environ.pop("LLM_PROVIDER", None)
    get_settings.cache_clear()
