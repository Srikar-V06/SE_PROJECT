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
requirements: [FR-7, FR-6.6, FR-6.8, NFR-22]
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

## Administrator sign-in

Follow-up to PR #65. FR-6.6 reserves administrator provisioning for a local
command. The browser offers an administrator sign-in view that uses the
same login endpoint and checks the current role before opening Admin.
Both Edge journeys passed with separate credentials created by the local
CLI, and verified that a USER session is revoked when rejected by this view.

## Global ledger loading

In the open Admin tab, the ledger button left the panel blank and could
submit a full page navigation when the current JavaScript had not loaded.
The button now uses an explicit non-submit type and displays loading, empty,
error or page-range feedback inside the Global ledger panel. The UI serves
versioned entry URLs and requires cache revalidation. The browser journey
checks both cache headers, a successful ledger request with no page
navigation, the empty state, and results after funding and reversal.
