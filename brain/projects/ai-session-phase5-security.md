---
title: Phase 5 security and transfer simulation
type: project
status: draft
created: 2026-11-28
updated: 2026-11-28
author: haneeshreddy9
tags: [phase-5, security, skills]
sources: ["Final_Project_Plan_v2.pdf", "docs/SRS.pdf", "scripts/local_check.py", "skills/simulate-transfer/scripts/simulate.py"]
links: ["[[testing-strategy]]", "[[ai-session-phase5-browser]]", "[[stage-three-review]]"]
requirements: [FR-6, SK-5, NFR-9, NFR-10, NFR-11, NFR-12, NFR-13, NFR-14, NFR-15, NFR-22, P-4, AC-SK-2, AC-SK-3]
---

## Goal

Verify Haneesh's Phase 5 security and skill assignments on feat/phase5 using the isolated data practices in [[testing-strategy]].

## Endpoint review

| Routes | Access rule and error handling |
|---|---|
| Health, register, login | Public. Registration accepts name, email and password and creates USER. Login returns the session token with no-store. Invalid credentials return 401. |
| Me, logout, own wallet list | Require an active session. Logout revokes it. Wallet lists are scoped to the authenticated user. |
| Create wallet, read wallet | A different user ID on creation returns 403. Reads require owner or ADMIN and conceal other wallets with 404. |
| Funding, reversal, reconciliation | Require ADMIN. A USER receives 403. Reconciliation uses a read snapshot. |
| Transfer | The caller owns the sender. Financial writes validate the key, UUIDs and strict integer amounts before posting. |
| Transaction details, ledger entries | Details require participation or ADMIN. USER history requires an owned wallet. Pagination and filter IDs are validated. |

The router rejects extra or repeated query fields, ambiguous security headers and unexpected bodies. Malformed JSON uses the validation error envelope. Uvicorn drops raw request targets from access logs and suppresses server exception details. Public ledger entry hashes support integrity checks. Authentication secrets stay out of ledger responses.

## What worked

The SQL check accepted the bound-query control and flagged all three dynamic-statement controls. The seed command created the demo database and refused a second run against the same path.

The simulation logged in all three accounts. Funding produced balances of 10000 and zero USD minor units. Replaying the 2000 transfer preserved its receipt and balances. Of two 6000 transfers, one posted and one returned INSUFFICIENT_FUNDS. B's read of A returned 404. Reconciliation passed with six entries and final balances of 2000 and 8000.

## Platform evidence

| Platform | local-check | Desktop and 360 px UI |
|---|---|---|
| macOS 26.5.2 arm64, Python 3.12.4 | Build, SQL check, Ruff, 92 pytest cases, server and health passed | Both Chrome journeys passed |
| Windows | Team run pending for this branch | Edge passed on the earlier Phase 5 base per [[ai-session-phase5-browser]] and [[stage-three-review]]. Branch rerun pending. |
| Linux | Team run pending | Team run pending |

## What failed

An initial exception middleware prevented a rollback test from observing its injected failure. Moving redaction to Uvicorn preserved exception propagation. The full rerun passed. Pytest reported a TestClient dependency deprecation warning.
