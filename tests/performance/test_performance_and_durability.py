"""SRS durability and opt-in performance verification."""

import math
import os
import socket
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from threading import Barrier, Event, Thread
from time import perf_counter
from uuid import uuid4

import httpx
import pytest
import uvicorn
from ledger_test_helpers import make_ledger_scenario

from ledger_api.db import SQLiteDatabase
from ledger_api.main import app
from ledger_api.repositories.ledger_entries import LedgerEntryRepository
from ledger_api.repositories.wallets import WalletRepository
from ledger_api.services.ledger_posting import PostingEntry, post_transaction
from ledger_api.services.reconciliation import reconcile


def test_committed_financial_state_survives_database_reopen(client, db):
    scenario = make_ledger_scenario(client)
    reopened = SQLiteDatabase(db.path)
    reopened.initialize()

    with reopened.connection() as conn:
        wallets = WalletRepository(conn)
        assert wallets.get(scenario["sender"]["wallet_id"])["balance_minor"] == 7500
        assert wallets.get(scenario["receiver"]["wallet_id"])["balance_minor"] == 2500
        assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
        assert conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 2
        assert LedgerEntryRepository(conn).verify_chain().overall_status == "PASS"


@pytest.mark.performance
@pytest.mark.skipif(
    os.getenv("RUN_PERFORMANCE") != "1",
    reason="set RUN_PERFORMANCE=1 to run SRS timing thresholds",
)
def test_ten_concurrent_client_transfer_and_read_latency(tmp_path, monkeypatch):
    monkeypatch.setenv("LEDGER_DB_PATH", str(tmp_path / "performance.sqlite3"))
    ready = Event()

    class ReadyServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets)
            ready.set()

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        server = ReadyServer(uvicorn.Config(app, log_level="warning"))
        thread = Thread(
            target=server.run,
            kwargs={"sockets": [listener]},
            daemon=True,
        )
        thread.start()
        assert ready.wait(15) and server.started
        base_url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        api = httpx.Client(base_url=base_url, timeout=10)
        scenario = make_ledger_scenario(api)

        try:
            _measure_concurrent_requests(base_url, api, scenario)
        finally:
            api.close()
            server.should_exit = True
            thread.join(10)


def _measure_concurrent_requests(base_url, api, scenario):
    count = 10
    clients = [httpx.Client(base_url=base_url, timeout=10) for _ in range(count)]
    try:
        for index, client in enumerate(clients):
            headers = scenario["sender_headers"] if index % 2 == 0 else scenario["receiver_headers"]
            assert client.get("/auth/me", headers=headers).status_code == 200

        _measure_warmed_clients(clients, scenario)
    finally:
        for client in clients:
            client.close()


def _measure_warmed_clients(clients, scenario):
    count = len(clients)
    gate = Barrier(count)

    def transfer(index):
        gate.wait(timeout=10)
        started = perf_counter()
        response = clients[index].post(
            "/transfers",
            headers={
                **scenario["sender_headers"],
                "Idempotency-Key": f"nfr1-transfer-{index}",
            },
            json={
                "sender_wallet_id": scenario["sender"]["wallet_id"],
                "recipient_wallet_id": scenario["receiver"]["wallet_id"],
                "amount_minor": 1,
            },
        )
        return response, (perf_counter() - started) * 1000

    with ThreadPoolExecutor(max_workers=count) as pool:
        transfer_results = list(pool.map(transfer, range(count)))
    assert all(response.status_code == 201 for response, _ in transfer_results)
    transfer_times = sorted(elapsed for _, elapsed in transfer_results)
    transfer_p95 = transfer_times[math.ceil(0.95 * count) - 1]

    gate = Barrier(count)

    def wallet_read(index):
        gate.wait(timeout=10)
        started = perf_counter()
        response = clients[index].get(
            f"/wallets/{scenario['sender']['wallet_id']}",
            headers=scenario["sender_headers"],
        )
        return response, (perf_counter() - started) * 1000

    with ThreadPoolExecutor(max_workers=count) as pool:
        read_results = list(pool.map(wallet_read, range(count)))
    assert all(response.status_code == 200 for response, _ in read_results)
    read_times = sorted(elapsed for _, elapsed in read_results)
    read_p95 = read_times[math.ceil(0.95 * count) - 1]
    print(
        f"NFR-1 measured transfer p95={transfer_p95:.1f} ms; "
        f"authorized wallet read p95={read_p95:.1f} ms; "
        f"median transfer={median(transfer_times):.1f} ms"
    )
    assert transfer_p95 <= 200 and read_p95 <= 100, (
        f"NFR-1 limits exceeded: transfer p95={transfer_p95:.1f} ms "
        f"(<=200 ms), authorized wallet read p95={read_p95:.1f} ms (<=100 ms)"
    )


@pytest.mark.performance
@pytest.mark.skipif(
    os.getenv("RUN_PERFORMANCE") != "1",
    reason="set RUN_PERFORMANCE=1 to build and reconcile the 10,000-entry ledger",
)
def test_reconciliation_of_ten_thousand_entries_within_five_seconds(client):
    scenario = make_ledger_scenario(client)
    db = app.state.auth.db
    with db.connection() as conn:
        wallets = WalletRepository(conn)
        sender = wallets.get(scenario["sender"]["wallet_id"])
        receiver = wallets.get(scenario["receiver"]["wallet_id"])

    now = "2026-11-28T00:00:00Z"
    with db.write_transaction() as conn:
        for index in range(4998):
            source, destination = (
                (sender, receiver) if index % 2 == 0 else (receiver, sender)
            )
            post_transaction(
                conn,
                transaction_id=str(uuid4()),
                transaction_type="TRANSFER",
                created_at=now,
                entries=(
                    PostingEntry(source["account_id"], "DEBIT", 1, "INR"),
                    PostingEntry(destination["account_id"], "CREDIT", 1, "INR"),
                ),
            )

    started = perf_counter()
    report = reconcile(db, app.state.auth.clock)
    elapsed = perf_counter() - started
    assert report.overall_status == "PASS"
    assert report.checked_entries == 10000
    assert report.checked_transactions == 5000
    assert elapsed <= 5, f"10,000-entry reconciliation took {elapsed:.2f}s"
    print(f"NFR-2 reconciled 10,000 entries in {elapsed:.2f}s")
