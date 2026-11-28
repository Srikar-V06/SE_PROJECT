"""Exercise the wallet API with synthetic accounts and an isolated real database."""

import os
import secrets
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from app.demo_seed import ACCOUNTS, seed
from ledger_api.main import app


def check(condition, step):
    if not condition:
        raise RuntimeError(f"{step}: FAIL")
    print(f"{step}: PASS")


def simulate(client, passwords):
    headers = {}
    wallets = {}
    for name, email, role in ACCOUNTS:
        login = client.post(
            "/auth/login", json={"email": email, "password": passwords[name]}
        )
        check(
            login.status_code == 200 and login.json()["role"] == role, f"Login {name}"
        )
        headers[name] = {"Authorization": "Bearer " + login.json()["token"]}
        if role == "USER":
            me = client.get("/auth/me", headers=headers[name])
            wallet = client.post(
                f"/users/{me.json()['user_id']}/wallets",
                headers=headers[name],
                json={"currency": "USD"},
            )
            check(wallet.status_code == 201, f"Create wallet {name}")
            wallets[name] = wallet.json()["wallet_id"]

    source = wallets["A"]
    dest = wallets["B"]

    def balances():
        return tuple(
            client.get(f"/wallets/{wallets[name]}", headers=headers[name]).json()[
                "balance_minor"
            ]
            for name in ("A", "B")
        )

    funding = client.post(
        f"/wallets/{source}/fund",
        json={"amount_minor": 10000},
        headers={**headers["ADMIN"], "Idempotency-Key": str(uuid4())},
    )
    check(
        funding.status_code == 201 and balances() == (10000, 0),
        "Funding (A=10000, B=0)",
    )

    def transfer(key, amount):
        return client.post(
            "/transfers",
            headers={**headers["A"], "Idempotency-Key": key},
            json={
                "sender_wallet_id": source,
                "recipient_wallet_id": dest,
                "amount_minor": amount,
            },
        )

    key = str(uuid4())
    first = transfer(key, 2000)
    check(first.status_code == 201, "Transfer")
    replay = transfer(key, 2000)
    check(
        replay.status_code == 201
        and replay.json() == first.json()
        and replay.headers.get("Idempotent-Replayed") == "true"
        and balances() == (8000, 2000),
        "Replay",
    )

    start = Barrier(2, timeout=10)

    def competing_transfer():
        start.wait()
        return transfer(str(uuid4()), 6000)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(competing_transfer) for _ in range(2)]
        responses = sorted((f.result() for f in futures), key=lambda r: r.status_code)
    winner, loser = responses
    check(
        winner.status_code == 201
        and loser.status_code == 422
        and loser.json()["code"] == "INSUFFICIENT_FUNDS",
        "Concurrent transfers",
    )

    denied = client.get(f"/wallets/{source}", headers=headers["B"])
    check(
        denied.status_code == 404 and denied.json()["code"] == "NOT_FOUND",
        "Owner access",
    )
    report = client.get("/admin/reconciliation", headers=headers["ADMIN"])
    check(
        report.status_code == 200
        and report.json()["overall_status"] == "PASS"
        and report.json()["checked_entries"] == 6,
        "Reconciliation",
    )
    check(balances() == (2000, 8000), "Final USD minor units (A=2000, B=8000)")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        path = Path(directory) / "simulation.sqlite3"
        passwords = {name: secrets.token_urlsafe(24) for name, _, _ in ACCOUNTS}
        seed(path, passwords)
        with (
            patch.dict(os.environ, LEDGER_DB_PATH=str(path)),
            TestClient(app) as client,
        ):
            simulate(client, passwords)
