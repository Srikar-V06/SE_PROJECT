---
title: Phase 6 live wallet demonstration
type: project
status: draft
created: 2026-11-29
updated: 2026-11-29
author: Vishwa-Pradyumna
tags: [phase-6, demo, rehearsal]
sources: ["Final_Project_Plan_v2.pdf", "docs/final-demo.md", "tests/demo/final_demo.py", "tests/browser/wallet_browser.py", "skills/simulate-transfer/SKILL.md"]
links: ["[[ai-session-phase5-reconciliation-ui]]", "[[testing-strategy]]"]
requirements: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, SK-5]
---

## Goal

Rehearse the public API and the browser workflow from
[[ai-session-phase5-reconciliation-ui]] on isolated synthetic data, following
[[testing-strategy]].

## What worked

The Windows cURL run returned the same receipt on replay. One of two competing
spends succeeded. SQLite rejected deletion of an entry, and a second reversal
returned ALREADY_REVERSED. Reconciliation passed with eight entries after
reversal. The final balances were 4000 and 6000 USD minor units.

The existing Chrome journey passed at widths of 1280 and 360 pixels.
The independent SK-5 run passed its replay, concurrency, owner rejection and
reconciliation checks with six entries and final balances of 2000 and 8000.

## What failed

The sandbox initially lacked access to the virtual environment's base Python.
The rehearsals ran with approved interpreter access. Playwright was installed
in the virtual environment. A whole-team rehearsal and attendance record remain
pending.
