---
title: Stage 2 design review and walkthrough
type: project
status: draft
created: 2026-12-04
updated: 2026-12-04
author: Srikar-V06
tags: [stage-2, design, review]
sources: ["docs/SRS.pdf", "docs/architecture.md", "docs/design/er-diagram.md", "docs/traceability-matrix.md", "PR #17", "PR #19", "PR #26"]
links: ["[[ai-session-api-design]]", "[[ai-session-phase2-brain-refine]]", "[[ai-session-dev-planning-ci]]", "[[testing-strategy]]"]
requirements: [SE-1, SE-2, SE-3, SE-4, SB-2, SK-2, SK-3, SK-4]
---

## Scope

Retrospective review of the Stage 2 design artifacts available in the
submission. The design predates the later implementation and release evidence.

## What worked

- Issue #12 and PR #17 capture the database design. The ER diagram and SQL
  schema describe users, sessions, accounts, wallets, transactions, ledger
  entries and idempotency records.
- PR #19 captures the layered design, provider boundaries, UML component and
  sequence diagrams, and the API contract. See [[ai-session-api-design]].
- PR #26 supplies the walking skeleton and first local-check workflow. It
  checks build, lint, tests, startup and health. See
  [[ai-session-dev-planning-ci]] and [[testing-strategy]].
- [[ai-session-phase2-brain-refine]] records the initial refinement. The current
  vault includes indexed, sourced notes for the topics it identified as
  incomplete. The query and refinement evaluations are linked from the
  submission checklist.

## Gaps and decisions

- The original local-check evaluation reported a lint failure. The project
  corrected it during subsequent work, as recorded in
  [[skill-eval-local-check]].
- The SRS wording on tokens needed clarification. The design returns an
  opaque token at login, persists only the digest, and checks expiry and
  revocation. See [[authentication-sessions]].
- The team can use the walkthrough below for a peer review. Attendance and
  sign-off entries belong in this note once the session has occurred.

## Walkthrough

1. Open the [architecture and UML diagrams](../../docs/architecture.md).
   Trace login from the browser to credential verification, then explain how
   a bearer session is validated and revoked.
2. Open the [ER diagram](../../docs/design/er-diagram.md). Trace a wallet to
   its backing account and each transaction to both ledger legs.
3. Walk the [transfer sequence](../../docs/design/transfer-sequence.md).
   Explain why key lookup, balanced postings, the cached balance and the
   replay record belong inside one transaction. Follow ADR-005 and ADR-006
   to [[sqlite-acid-wal]] and [[idempotency-keys]].
4. Run `python scripts/local_check.py` and use
   [the traceability matrix](../../docs/traceability-matrix.md) to identify
   one automated check for each workflow.
