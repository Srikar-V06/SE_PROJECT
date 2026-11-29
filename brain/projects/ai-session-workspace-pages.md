---
title: Workspace navigation and administrator page
type: project
status: draft
created: 2026-11-30
updated: 2026-11-30
author: Srikar-V06
tags: [ui, navigation, admin]
sources: ["src/ledger_api/static/app.js", "src/ledger_api/routes.py", "tests/browser/wallet_browser.py"]
links: ["[[ai-session-dashboard-visual-refresh]]", "[[ai-session-phase5-browser]]"]
requirements: [FR-7, FR-6.8, NFR-22]
---

## Goal

Make each workspace menu item open a distinct page and group the privileged
operations on an administrator page.

## What worked

The existing fragment URLs select a single authenticated view and support
browser history within the in-memory session. Admin groups funding, reversal,
reconciliation, wallet and transaction lookups, and global ledger pagination
using the existing role-checked API. The desktop and 360-pixel Edge journeys
passed, including the normal-user direct link and the original transfer retry.

## What failed

The prior sidebar only highlighted sections of the same dashboard. The
browser test now checks that one page is visible and that the URL, heading
and current navigation item agree.
