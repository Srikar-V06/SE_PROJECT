---
title: Stage 4 documentation review and mock viva
type: project
status: draft
created: 2026-11-29
updated: 2026-11-29
author: Srikar-V06
tags: [phase-6, documentation]
sources: ["docs/SRS.pdf", "docs/traceability-matrix.md", "docs/final-demo.md", "PR #62", "PR #63"]
links: ["[[ai-session-phase6-release]]", "[[stage-three-review]]"]
requirements: [SE-1, SE-2, SE-4, SB-1, SB-2, SB-3]
---

## Review

Srikar completed the documentation workstream after exchanging Phase 6 assignments with Bharath. At main commit 2525ca2, PR #62 supplied release evidence and PR #63 supplied the rehearsal. The Windows default suite passed 100 cases and skipped the two opt-in measurements. See [[ai-session-phase6-release]] for the measured Windows and macOS results and hosted checks. The final pass corrected four documents with obsolete requirement references and rebuilt the vault index.

## Outstanding evidence

Review the writer-timeout discrepancy and platform-specific latency results in [[stage-three-review]]. Hosted tests across three operating systems and recorded browser runs do not establish that each teammate performed the requested local-check. Branch-protection settings, earlier formal peer reviews, and individual teach-backs still need human verification. Record the actual attendees and observations after the viva.

## Mock viva rehearsal

| Question | What to show and explain |
|---|---|
| A transfer committed but the receipt disappeared. What does Retry do? | In the final demo, retry the same payload and key. Show the replay header and original transaction ID. Explain the per-user key and atomic commit of the replay record. |
| How can a report stay consistent while another transfer commits? | Open ADR-007 and the concurrent-commit reconciliation test. Identify the first read in the transaction and explain why later reads see the same snapshot. |
| How would the team detect a changed ledger entry? | Follow ADR-009 to the hash-chain verifier. Use the corruption test on a temporary database and explain the first failing ID. |
| What prevents one user from reading another wallet? | Follow the bearer-session lookup to the owner check. Compare a concealed wallet read (404) with an unauthorized ADMIN operation (403). |
| Which release claims need qualification? | Find FR-3.5 and NFR-1 in the matrix. Quote the configured timeout and explain why different machines produced different latency results. |

Use the synthetic accounts and commands in [the rehearsal guide](../../docs/final-demo.md).
