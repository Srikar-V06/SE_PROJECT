"""Presenter-driven cURL rehearsal. See docs/final-demo.md for the running order."""

import json
import os
import secrets
import sqlite3
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier
from uuid import uuid4

import pytest

from app.cli import main as provision_admin


def test_final_demo(live_api):
    base = live_api.removesuffix("/app/")

    def request(method, path, *, token=None, key=None, body=None, status=200):
        # cURL reads credentials and JSON from stdin, outside the process arguments.
        config = []
        if token:
            config.append(("header", "Authorization: Bearer " + token))
        if key:
            config.append(("header", "Idempotency-Key: " + key))
        if body is not None:
            config.extend(
                [
                    ("header", "Content-Type: application/json"),
                    ("data-binary", json.dumps(body)),
                ]
            )
        result = subprocess.run(
            [
                "curl",
                "-q",
                "--silent",
                "--show-error",
                "--noproxy",
                "*",
                "--max-time",
                "45",
                "--config",
                "-",
                "--request",
                method,
                "--write-out",
                "\\n%{http_code}",
                base + path,
            ],
            input="".join(f"{name} = {json.dumps(value)}\n" for name, value in config),
            capture_output=True,
            text=True,
            check=True,
        )
        payload, code = result.stdout.rsplit("\n", 1)
        print(f"{method} {path} -> {code}")
        if status is not None:
            assert int(code) == status
        return int(code), json.loads(payload)

    def account(name, admin=False):
        credentials = {
            "email": f"{name}@example.org",
            "password": secrets.token_urlsafe(24),
        }
        _, user = request(
            "POST", "/auth/register", body={"name": name, **credentials}, status=201
        )
        if admin:
            provision_admin(["grant-admin", "--email", credentials["email"]])
        _, login = request("POST", "/auth/login", body=credentials)
        return user["user_id"], login["token"]

    def wallet(name):
        user, token = account(name)
        _, created = request(
            "POST",
            f"/users/{user}/wallets",
            token=token,
            body={"currency": "USD"},
            status=201,
        )
        return created["wallet_id"], token

    sender, alice = wallet("alice")
    recipient, bob = wallet("bob")
    _, admin = account("admin", admin=True)
    request(
        "POST",
        f"/wallets/{sender}/fund",
        token=admin,
        key=str(uuid4()),
        body={"amount_minor": 10000},
        status=201,
    )

    def transfer(amount, key, status):
        return request(
            "POST",
            "/transfers",
            token=alice,
            key=key,
            status=status,
            body={
                "sender_wallet_id": sender,
                "recipient_wallet_id": recipient,
                "amount_minor": amount,
            },
        )

    key = str(uuid4())
    _, original = transfer(2000, key, 201)
    _, replay = transfer(2000, key, 201)
    assert replay == original
    tx = original["transaction_id"]
    print(f"Same key returned the original transfer {tx}")

    start = Barrier(2, timeout=10)

    def compete():
        start.wait()
        return transfer(6000, str(uuid4()), None)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(compete) for _ in range(2)]
        winner, loser = sorted((f.result() for f in futures), key=lambda r: r[0])
    assert winner[0] == 201
    assert loser[0] == 422 and loser[1]["code"] == "INSUFFICIENT_FUNDS"
    print("One competing spend posted and the other exceeded the remaining balance")

    _, history = request("GET", f"/ledger-entries?wallet_id={sender}", token=alice)
    assert len(history["entries"]) == 3
    assert sum(e["transaction_id"] == tx for e in history["entries"]) == 1
    _, details = request("GET", f"/transactions/{tx}", token=alice)
    assert details == original

    with (
        closing(sqlite3.connect(os.environ["LEDGER_DB_PATH"])) as conn,
        pytest.raises(sqlite3.IntegrityError, match="append-only"),
    ):
        conn.execute("DELETE FROM ledger_entries WHERE entry_id = 1")
    print("SQLite rejected deletion of the first posted entry")

    path = f"/transactions/{tx}/reverse"
    _, reversal = request("POST", path, token=admin, key=str(uuid4()), status=201)
    assert reversal["reversal_of_transaction_id"] == tx
    _, rejection = request("POST", path, token=admin, key=str(uuid4()), status=409)
    assert rejection["code"] == "ALREADY_REVERSED"
    _, report = request("GET", "/admin/reconciliation", token=admin)
    assert (
        report["overall_status"],
        report["checked_transactions"],
        report["checked_wallets"],
        report["checked_entries"],
    ) == ("PASS", 4, 2, 8)
    print("Reconciliation PASS across 4 transactions, 2 wallets and 8 entries")

    for wallet_id, token, expected in [(sender, alice, 4000), (recipient, bob, 6000)]:
        _, balance = request("GET", f"/wallets/{wallet_id}", token=token)
        assert balance["balance_minor"] == expected
    for token in (alice, bob, admin):
        request("POST", "/auth/logout", token=token)
        request("GET", "/auth/me", token=token, status=401)
