---
title: AI session - user transaction display
type: project
status: draft
created: 2026-11-30
updated: 2026-11-30
author: BharathVikas-T
tags: [ui, transactions, privacy]
sources: ["src/ledger_api/static/operations.js", "src/ledger_api/static/app.js"]
links: ["[[ai-session-workspace-pages]]", "[[ai-session-phase5-reconciliation-ui]]"]
requirements: [FR-7]
---

## Goal

Keep internal sequential ledger entry numbers out of transaction views shown to
regular wallet users while retaining them in administrator views.

## Changes made

- Regular users see transaction entry date, direction and amount without the
  internal `entry_id` label/number in receipts and wallet history.
- Administrators retain entry numbers in receipts, wallet history and the
  global ledger view for audit work.

## Verification

Static verification is pending. No tests were added or run in this session.

## Related

See [[ai-session-workspace-pages]] for workspace page behavior and
[[ai-session-phase5-reconciliation-ui]] for ledger history design.
