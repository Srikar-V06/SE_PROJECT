"""End-to-end financial lifecycle across the public API."""

from ledger_test_helpers import make_ledger_scenario


def test_complete_financial_lifecycle(client):
    scenario = make_ledger_scenario(client)
    transfer = scenario["transfer"]

    # A retry returns the original receipt and does not post a second transfer.
    replay = client.post(
        "/transfers",
        headers={
            **scenario["sender_headers"],
            "Idempotency-Key": "ledger-test-transfer",
        },
        json={
            "sender_wallet_id": scenario["sender"]["wallet_id"],
            "recipient_wallet_id": scenario["receiver"]["wallet_id"],
            "amount_minor": 2500,
        },
    )
    assert replay.status_code == 201
    assert replay.json() == transfer
    assert replay.headers["Idempotent-Replayed"] == "true"

    details = client.get(
        f"/transactions/{transfer['transaction_id']}",
        headers=scenario["sender_headers"],
    )
    assert details.status_code == 200
    assert details.json() == transfer

    history = client.get(
        "/ledger-entries",
        headers=scenario["sender_headers"],
        params={"wallet_id": scenario["sender"]["wallet_id"]},
    )
    assert history.status_code == 200
    assert transfer["transaction_id"] in {
        entry["transaction_id"] for entry in history.json()["entries"]
    }

    reversal = client.post(
        f"/transactions/{transfer['transaction_id']}/reverse",
        headers={
            **scenario["admin_headers"],
            "Idempotency-Key": "system-lifecycle-reversal",
        },
    )
    assert reversal.status_code == 201
    assert reversal.json()["reversal_of_transaction_id"] == transfer["transaction_id"]

    reconciliation = client.get(
        "/admin/reconciliation", headers=scenario["admin_headers"]
    )
    assert reconciliation.status_code == 200
    assert reconciliation.json()["overall_status"] == "PASS"
    assert reconciliation.json()["checked_transactions"] == 3

    sender = client.get(
        f"/wallets/{scenario['sender']['wallet_id']}",
        headers=scenario["sender_headers"],
    )
    receiver = client.get(
        f"/wallets/{scenario['receiver']['wallet_id']}",
        headers=scenario["receiver_headers"],
    )
    assert sender.json()["balance_minor"] == 10000
    assert receiver.json()["balance_minor"] == 0

    assert client.post("/auth/logout", headers=scenario["sender_headers"]).status_code == 200
    assert client.get("/auth/me", headers=scenario["sender_headers"]).status_code == 401
