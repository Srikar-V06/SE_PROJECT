---
title: Submission 2 design and vault verification
type: project
status: draft
created: 2026-12-04
updated: 2026-12-04
author: Srikar-V06
tags: [ai-session, submission, stage-2, design]
sources: ["README.md", "docs/architecture.md", "docs/traceability-matrix.md"]
links: ["[[stage-two-review]]", "[[sqlite-acid-wal]]", "[[idempotency-keys]]", "[[skill-eval-brain-refine]]"]
requirements: [SE-1, SE-2, SB-1, SB-2, SK-2, SK-3, SK-4]
---

## Goal

Check main at `2e9cf5a` against the Submission 2 deliverables and close
the documentation and skill-layout gaps.

## What worked

- Used the existing design and linked the UML and ER diagrams from its entry
  point. Verified that each ADR links to an existing brain note.
- Applied the refinement workflow from [[skill-eval-brain-refine]]. The inbox
  has no notes awaiting classification and the resource notes have sources,
  distillations and index entries. Updated evaluation links to the relocated
  skills.
- Exercised brain-query with the question “Why must transfer retries and
  ledger posting share a transaction?” [[sqlite-acid-wal]] explains the
  SQLite write boundary. [[idempotency-keys]] explains that the replay
  record and postings must commit together so a retry sees the prior result.

## What needed correction

The Stage 2 review was missing and the two brain skills were at flat paths.
Added [[stage-two-review]], moved the skills to the two required paths, and
updated skill validation to discover nested definitions.

## Verification

All three repository validators passed. The citation and path check covered
10 ADRs, five skills, 55 indexed notes, and four diagrams. A temporary invalid
nested skill was rejected. The Windows local-check run passed build, lint,
tests, server startup, health and the SQL check. Pytest passed 100 cases and
skipped the two opt-in performance cases.

## CI dependency mismatch

PR #68's fresh CI environments resolved FastAPI 0.165.1 with OpenTelemetry
1.46.0. FastAPI passed optional arguments to `get_logger` positionally.
OpenTelemetry 1.46.0 made those arguments keyword-only, causing requests
to raise `TypeError` and the browser tests to time out.
The local submission audit ran with FastAPI 0.135.2 and passed.
The project metadata now constrains OpenTelemetry to versions below 1.46
until the supported FastAPI release uses the updated logger API.

A fresh Windows environment reproduced the health endpoint failure with the
same dependency versions as CI. With OpenTelemetry 1.45.3, dependency checks
passed, the backend suite passed 100 tests with two opt-in benchmarks
skipped, and both Edge browser journeys passed.

- [GitHub Actions failure](https://github.com/Srikar-V06/SE_PROJECT/actions/runs/47387251851)
- [OpenTelemetry 1.46.0 release notes](https://github.com/open-telemetry/opentelemetry-python/releases/tag/v1.46.0)
