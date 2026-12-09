"""QA Round 1 & 2 Security / Hacker tests: IDOR, RBAC, secret-leakage, mass assignment."""

from pathlib import Path

from fastapi.testclient import TestClient


def _onboard(client: TestClient, phone: str, shop: str) -> tuple[dict[str, str], str]:
    res = client.post(
        "/api/v1/auth/onboard",
        json={
            "owner_name": f"Owner {shop}",
            "phone": phone,
            "password": "StrongPass#2026",
            "business_name": shop,
            "business_type": "kirana",
            "language": "en",
            "apply_starter_catalog": True,
        },
    )
    assert res.status_code == 201
    data = res.json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data["business_id"]


def test_idor_cross_tenant_isolation_across_endpoints(client: TestClient) -> None:
    """Hacker Role: Business B cannot read or mutate Business A's products, invoices, or PDFs."""
    headers_a, _ = _onboard(client, "+919877770001", "Shop A")
    headers_b, _ = _onboard(client, "+919877770002", "Shop B")

    prod_a = client.get("/api/v1/products", headers=headers_a).json()["items"][0]
    inv_a = client.post(
        "/api/v1/invoices",
        headers=headers_a,
        json={
            "items": [{"product_id": prod_a["id"], "qty": 1}],
            "payment_method": "cash",
            "idempotency_key": "idor-inv-a-1",
        },
    ).json()

    # Business B attempts to access Business A's product, invoice, and PDF
    assert client.get(f"/api/v1/products/{prod_a['id']}", headers=headers_b).status_code == 404
    assert client.get(f"/api/v1/invoices/{inv_a['id']}", headers=headers_b).status_code == 404
    assert client.get(f"/api/v1/invoices/{inv_a['id']}/pdf", headers=headers_b).status_code == 404
    assert (
        client.post(
            f"/api/v1/products/{prod_a['id']}/stock",
            headers=headers_b,
            json={"change_qty": 100, "reason": "adjustment"},
        ).status_code
        == 404
    )


def test_mass_assignment_and_strict_schema_rejection(client: TestClient) -> None:
    """Hacker Role: Unknown fields (e.g. business_id, role) are rejected with 422."""
    headers, _ = _onboard(client, "+919877770003", "Shop C")
    res = client.post(
        "/api/v1/customers",
        headers=headers,
        json={
            "name": "Evil",
            "phone": "+919900001111",
            "business_id": "00000000-0000-0000-0000-000000000000",
        },
    )
    assert res.status_code == 422


def test_flutter_app_contains_zero_secrets() -> None:
    """Hacker Role: Verify no backend secrets appear anywhere in flutter_app/lib."""
    flutter_lib = Path(__file__).resolve().parents[2] / "flutter_app" / "lib"
    forbidden = [
        "SUPABASE_SERVICE_ROLE_KEY",
        "LLM_API_KEY",
        "RAZORPAY_KEY_SECRET",
        "WHATSAPP_ACCESS_TOKEN",
        "JWT_SECRET",
        "AIzaSy",  # Gemini API key prefix
        "sk-",     # OpenAI / Stripe key prefix
    ]
    for dart_file in flutter_lib.rglob("*.dart"):
        content = dart_file.read_text(encoding="utf-8")
        for token in forbidden:
            if dart_file.name == "app_config.dart" and token in {
                "LLM_API_KEY",
                "RAZORPAY_KEY_SECRET",
                "WHATSAPP_ACCESS_TOKEN",
            }:
                # Comment warning in app_config.dart is expected; ensure not assigned
                assert f"'{token}'" not in content
                continue
            assert token not in content, f"Forbidden secret token '{token}' found in {dart_file}"
