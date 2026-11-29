"""Focused authorization and identity-boundary checks."""

from test_wallet_operations_api import create_wallet, promote_admin, register_login


def test_untrusted_identity_and_role_fields_are_rejected(client):
    owner, headers = register_login(client, "security-owner@example.org")
    wallet = create_wallet(client, owner, headers)

    assert "token" not in owner
    assert "password" not in owner
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer invalid"}).status_code == 401

    forged_owner = client.post(
        f"/users/{owner['user_id']}/wallets",
        headers=headers,
        json={"currency": "INR", "user_id": "attacker-selected", "role": "ADMIN"},
    )
    assert forged_owner.status_code == 400

    forged_role = client.post(
        "/auth/register",
        json={
            "name": "Injected",
            "email": "security-injection@example.org",
            "password": "secure-test-password",
            "role": "ADMIN",
        },
    )
    assert forged_role.status_code == 400

    _other, other_headers = register_login(client, "security-other@example.org")
    hidden_wallet = client.get(
        f"/wallets/{wallet['wallet_id']}", headers=other_headers
    )
    assert hidden_wallet.status_code == 404
    assert client.get("/users/me/wallets", headers=other_headers).json() == []


def test_user_cannot_reach_administrator_financial_routes(client):
    owner, user_headers = register_login(client, "security-user@example.org")
    admin, admin_headers = register_login(client, "security-admin@example.org")
    promote_admin(admin["user_id"])
    wallet = create_wallet(client, owner, user_headers)
    funding = client.post(
        f"/wallets/{wallet['wallet_id']}/fund",
        headers={**admin_headers, "Idempotency-Key": "security-admin-fund"},
        json={"amount_minor": 100},
    )
    assert funding.status_code == 201

    user_funding = client.post(
        f"/wallets/{wallet['wallet_id']}/fund",
        headers={**user_headers, "Idempotency-Key": "security-user-fund"},
        json={"amount_minor": 100},
    )
    user_reversal = client.post(
        f"/transactions/{funding.json()['transaction_id']}/reverse",
        headers={**user_headers, "Idempotency-Key": "security-user-reverse"},
    )
    user_reconciliation = client.get(
        "/admin/reconciliation", headers=user_headers
    )
    assert [
        user_funding.status_code,
        user_reversal.status_code,
        user_reconciliation.status_code,
    ] == [403, 403, 403]

    missing_session_reconciliation = client.get("/admin/reconciliation")
    assert missing_session_reconciliation.status_code == 401
