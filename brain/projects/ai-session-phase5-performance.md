---
title: Phase 5 performance and durability verification
type: project
status: draft
created: 2026-11-28
updated: 2026-11-28
author: BharathVikas-T
tags: [phase-5, performance, durability]
sources: ["docs/SRS.pdf", "docs/test-plan.md", "tests/performance/test_performance_and_durability.py"]
links: ["[[testing-strategy]]", "[[sqlite-acid-wal]]"]
requirements: [NFR-1, NFR-2, NFR-7]
---

## Goal

Verify restart durability and measure SRS performance limits using synthetic
accounts and an isolated SQLite database, guided by [[testing-strategy]].

## What worked

The reopen test confirmed committed wallet balances, WAL mode, transaction
count and hash-chain integrity after reopening the file database. A valid
10,000-entry / 5,000-transaction ledger reconciled successfully in 0.18 seconds
on Windows 11 (10.0.26300), Python 3.13.5. The test is opt-in with
`RUN_PERFORMANCE=1` because shared CI timing is noisy.

## What failed

The warmed, local HTTP benchmark with ten authenticated clients measured
transfer p95 at 234.3 ms (SRS limit 200 ms) and authorized wallet-read p95 at
123.9 ms (SRS limit 100 ms). Thus NFR-1 is not met on this local Windows run.
The first in-process benchmark was discarded after replacing TestClient timing
with real loopback HTTP. Investigate the latency and rerun on the Linux and
macOS CI runners before marking NFR-1 complete.

## Related

NFR-1, NFR-2, NFR-7; Phase 5 performance and durability; PR pending.
