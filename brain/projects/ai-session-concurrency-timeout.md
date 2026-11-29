---
title: AI session - SQLite concurrency timeout
type: project
status: draft
created: 2026-11-29
updated: 2026-11-29
author: BharathVikas-T
tags: [sqlite, concurrency, ci]
sources: ["tests/concurrency/test_wallet_write_load.py", "docs/adr/ADR-005-concurrency.md", "PR #60 CI failure"]
links: ["[[race-conditions]]", "[[sqlite-acid-wal]]"]
requirements: [FR-3, C-4, NFR-5]
---

## Goal

Resolve intermittent HTTP 503 `DB_BUSY` responses when 50 distinct transfers
compete to write to the same SQLite database in the CI load test.

## What changed

Raised the default SQLite busy timeout from 5 to 30 seconds and aligned the
database settings test, README, architecture description and ADRs. The
transaction model remains serialized with `BEGIN IMMEDIATE`; requests still
return `DB_BUSY` if a lock remains unavailable after the timeout.

## What worked

The reported concurrency test passed once locally before the change, indicating
the failure is intermittent. The longer SQLite wait is intended to let queued
writers complete on slower CI runners.

## What failed

The GitHub Actions failure could not be reproduced locally before the change.
The full coverage suite and repeated concurrency runs are pending verification.

## Related

PR #60 CI run 46280159850; related to [[race-conditions]] and [[sqlite-acid-wal]].
