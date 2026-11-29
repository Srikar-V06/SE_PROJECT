"""Final consistency checks for corrupted ledger copies."""

from uuid import uuid4

import pytest
from ledger_test_helpers import make_ledger_scenario

from ledger_api.db import SQLiteDatabase
from ledger_api.main import app
from ledger_api.repositories.ledger_entries import LedgerEntryRepository
from ledger_api.services.reconciliation import reconcile


@pytest.fixture
def corrupted_copy(client, db, tmp_path, monkeypatch):
    scenario = make_ledger_scenario(client)
    copy = SQLiteDatabase(tmp_path / "integrity-copy.sqlite3")
    with db.connection() as source, copy.connection() as destination:
        source.backup(destination)
    monkeypatch.setattr(app.state.auth, "db", copy)
    return scenario, copy


@pytest.mark.parametrize("corruption", ["previous_hash", "entry_id_gap"])
def test_chain_verification_finds_link_or_sequence_corruption(
    corrupted_copy, corruption
):
    scenario, copy = corrupted_copy
    first_entry_id = scenario["funding"]["entries"][0]["entry_id"]
    with copy.write_transaction() as conn:
        conn.execute("DROP TRIGGER ledger_entries_no_update")
        if corruption == "previous_hash":
            conn.execute(
                "UPDATE ledger_entries SET prev_hash = ? WHERE entry_id = ?",
                ("f" * 64, first_entry_id),
            )
        else:
            conn.execute(
                "UPDATE ledger_entries SET entry_id = ? WHERE entry_id = ?",
                (100, first_entry_id),
            )

    with copy.connection() as conn:
        report = LedgerEntryRepository(conn).verify_chain()

    assert report.overall_status == "FAIL"
    assert report.first_failing_entry_id == (
        2 if corruption == "entry_id_gap" else first_entry_id
    )
    assert report.reason in {
        "Previous hash does not match",
        "Unexpected entry ID sequence",
    }


def test_reconciliation_identifies_a_transaction_without_postings(corrupted_copy):
    _scenario, copy = corrupted_copy
    orphan_id = str(uuid4())
    with copy.write_transaction() as conn:
        conn.execute(
            "INSERT INTO transactions(transaction_id, type, description, created_at) "
            "VALUES (?, 'TRANSFER', ?, ?)",
            (orphan_id, "synthetic integrity test", "2026-11-29T00:00:00Z"),
        )

    report = reconcile(copy, app.state.auth.clock)

    assert report.overall_status == "FAIL"
    assert report.failing_transaction_ids == [orphan_id]
    assert report.checked_transactions == 3
