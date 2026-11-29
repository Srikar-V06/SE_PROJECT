---
title: Phase 5 API system lifecycle tests
type: project
status: draft
created: 2026-11-28
updated: 2026-11-28
author: BharathVikas-T
tags: [phase-5, system-tests, api]
sources: ["docs/SRS.pdf", "docs/test-plan.md", "tests/ledger_test_helpers.py"]
links: ["[[testing-strategy]]", "[[ai-session-phase5-browser]]"]
requirements: [TQ-3, FR-1, FR-2, FR-3, FR-4, FR-5, FR-6]
---

## Goal

Add an API system test for the required financial lifecycle and verify it against
an isolated temporary SQLite database, following [[testing-strategy]].

## What worked

`tests/system/test_financial_lifecycle.py` now covers replay of a transfer,
transaction detail and wallet history reads, reversal, clean reconciliation,
restored wallet balances and logout revocation. Existing scenario helpers supply
synthetic accounts and minor-unit amounts. The focused test passed, and the
complete suite passed with 96 tests.

## What failed

The first Ruff run found import-order and unused-variable issues in the new
Phase 5 tests. Those were corrected. Full repository lint and cross-platform
CI evidence are still pending.

## Related

TQ-3; Phase 5 system tests; PR pending.
