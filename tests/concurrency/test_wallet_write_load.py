"""Financial correctness under simultaneous writes to one wallet."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Barrier

from test_wallet_operations_api import create_wallet, promote_admin, register_login

from ledger_api.main import app
from ledger_api.repositories.wallets import WalletRepository


def test_fifty_distinct_transfers_to_one_wallet_are_serialized(client):
    sender_user, sender_headers = register_login(client, "load-sender@example.org")
    receiver_user, receiver_headers = register_login(client, "load-receiver@example.org")
    admin, admin_headers = register_login(client, "load-admin@example.org")
    promote_admin(admin["user_id"])
    sender = create_wallet(client, sender_user, sender_headers)
    receiver = create_wallet(client, receiver_user, receiver_headers)

    funded = client.post(
        f"/wallets/{sender['wallet_id']}/fund",
        headers={**admin_headers, "Idempotency-Key": "load-test-funding"},
        json={"amount_minor": 10000},
    )
    assert funded.status_code == 201

    count = 50
    gate = Barrier(count)

    def send(index):
        gate.wait(timeout=15)
        return client.post(
            "/transfers",
            headers={
                **sender_headers,
                "Idempotency-Key": f"load-transfer-{index}",
            },
            json={
                "sender_wallet_id": sender["wallet_id"],
                "recipient_wallet_id": receiver["wallet_id"],
                "amount_minor": 1,
            },
        )

    with ThreadPoolExecutor(max_workers=count) as pool:
        futures = [pool.submit(send, index) for index in range(count)]
        responses = [future.result(timeout=60) for future in as_completed(futures)]

    assert all(response.status_code == 201 for response in responses), [
        (response.status_code, response.text)
        for response in responses
        if response.status_code != 201
    ]
    assert len({response.json()["transaction_id"] for response in responses}) == count

    with app.state.auth.db.connection() as conn:
        wallets = WalletRepository(conn)
        assert wallets.get(sender["wallet_id"])["balance_minor"] == 9950
        assert wallets.get(receiver["wallet_id"])["balance_minor"] == 50
        assert conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 51
