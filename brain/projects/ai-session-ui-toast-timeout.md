---
title: AI session - UI popup timeout and funding guidance
type: project
status: draft
created: 2026-11-30
updated: 2026-11-30
author: BharathVikas-T
tags: [ui, notifications, wallet-funding]
sources: ["src/ledger_api/static/app.js", "src/ledger_api/static/index.html", "docs/developer-guide.md"]
links: ["[[ai-session-phase4-ui-shell]]", "[[ai-session-phase4-funding]]"]
requirements: [FR-1.5, FR-7]
---

## Goal

Make wallet status popups disappear automatically and explain how to fund a
zero-balance wallet for local transfer testing.

## Changes made

- Success, error and informational status messages clear after four seconds.
- A new status message cancels the previous message timer.
- The `Loading…` status stays visible until the request completes.
- The transfer form explains that an ADMIN must fund a wallet before it can
  send a transfer.

## Funding behavior

New wallets intentionally start at zero. The administrator-only funding
operation posts synthetic test funds from the system treasury to a wallet;
ordinary users cannot fund wallets.

## Verification

Static verification is pending. No automated tests were added or run in this
session.

## Related

See [[ai-session-phase4-funding]] and the local demo instructions in
`docs/developer-guide.md`.
