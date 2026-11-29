---
title: Phase 6 final ledger integrity tests
type: project
status: draft
created: 2026-11-29
updated: 2026-11-29
author: BharathVikas-T
tags: [phase-6, integrity, tests]
sources: ["docs/SRS.pdf", "docs/test-plan.md", "docs/adr/ADR-007.md"]
links: ["[[hash-chain-integrity]]", "[[testing-strategy]]"]
requirements: [FR-4.5, FR-5.4, AC-4.3, AC-5.2]
---

## Goal

Extend the final integrity evidence with isolated corruption cases, using the
ledger invariants described in [[hash-chain-integrity]].

## What worked

`tests/integrity/test_final_integrity.py` now checks broken previous-hash
references, gaps in sequential entry IDs, and transactions without postings.
Each case uses a temporary database copy and leaves the main test database
untouched. The three focused cases pass.

## What failed

The first sequence-gap assertion expected the moved entry ID. The verifier
correctly reports the first row encountered whose ID no longer equals the
expected sequence (entry 2), so the test now asserts that behavior.

## Related

Phase 6 final integrity task; Issue and PR pending.
