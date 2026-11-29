---
title: Phase 6 release verification
type: project
status: draft
created: 2026-11-29
updated: 2026-11-29
author: haneeshreddy9
tags: [release, verification, traceability]
sources: ["Final_Project_Plan_v2.pdf", "docs/SRS.pdf", "docs/traceability-matrix.md", "docs/adr/ADR-009-hash-chain-entry-id.md", "https://github.com/Srikar-V06/SE_PROJECT/issues/12", "https://github.com/Srikar-V06/SE_PROJECT/pulls?q=is%3Apr+is%3Amerged", "https://github.com/Srikar-V06/SE_PROJECT/actions/runs/46285476348", "https://github.com/Srikar-V06/SE_PROJECT/actions/runs/46285476351"]
links: ["[[hash-chain-integrity]]", "[[stage-three-review]]", "[[ai-session-concurrency-timeout]]", "[[ai-session-phase5-performance]]"]
requirements: [SE-3, SB-2, SB-3, P-1, P-2, P-3, P-4, TQ-6, FR-4.5, FR-5.4]
---

## Goal

Prepare Haneesh's Stage 4 release evidence against SRS v2.0 and the merged base
`eb2f9cb`. The traceability matrix lists the seven feature groups, their
individual requirements and all ten other requested families. The changelog
describes this candidate under Unreleased.

## What worked

| Verification | Observed result |
|---|---|
| Hosted workflows for the exact base SHA | [CI](https://github.com/Srikar-V06/SE_PROJECT/actions/runs/46285476348) and [Wallet browser tests](https://github.com/Srikar-V06/SE_PROJECT/actions/runs/46285476351) succeeded on main. CI includes the three-OS pytest matrix, build, lint, secret scan and documentation checks. These runs predate the local release-document changes. |
| Live local-check on Apple silicon, macOS 26.5.2, Python 3.12.4 | `BROWSER_CHANNEL=chrome python scripts/local_check.py --browser` passed SQL inspection, build, Ruff, 100 pytest cases, two Chrome viewports, server startup and health. Two opt-in timing cases were skipped by the default suite. |
| Supplemental measurements | `RUN_PERFORMANCE=1 python -m pytest -q -s tests/performance/test_performance_and_durability.py` passed all three cases. Ten-client transfer p95 was 32.0 ms and wallet-read p95 was 11.8 ms. Reconciliation checked 10,000 entries in 0.04 s. The earlier Windows p95 measurements exceeded both limits, as recorded in [[ai-session-phase5-performance]]. |
| JavaScript and product skill | Both money conversion tests passed. The live simulate-transfer run verified one successful competing transfer, a rejected overdraft, replay, owner rejection, six reconciled entries and final balances of 2000 and 8000 minor units. |

### Skill evidence

| Skill | Evaluation |
|---|---|
| brain-ingest | Exercised in a temporary vault copy. Ingested ADR-009 as a resource with source, schema, sections, wikilink, index and log entries. Link and schema checks passed. |
| brain-refine | The documented cases in `docs/skill-evals/brain-refine.md` passed for identifying gaps and running validators. The index still contains duplicate sections and flags incomplete resources for their owners. |
| brain-query | Live question and note-grounded answer below. Earlier evaluation in [[skill-eval-brain-query]]. |
| local-check | Live release-base run passed all five steps, SQL check and optional browser suite. |
| simulate-transfer | Live release-base run passed each scenario check. Earlier evaluation in [[ai-session-phase5-security]]. |

### Live brain-query and walkthrough

**Question.** Why assign an entry ID before inserting it, and how is a broken chain reported?

**Answer from the vault.** The sequential ID is an input to the entry hash.
The writer computes the ID and hash before appending the row in the same financial
transaction. Verification reads entries in ascending order, recomputes their
hashes and reports the first failing entry. [[hash-chain-integrity]]

1. Open [[hash-chain-integrity]] and identify FR-4.5 and FR-5.4.
2. Open [ADR-009](../../docs/adr/ADR-009-hash-chain-entry-id.md). The previous hash links the entries. Assigning the next ID under the writer lock makes the ID available to the digest before insertion.
3. Follow [LedgerEntryRepository.append](../../src/ledger_api/repositories/ledger_entries.py) to [compute_entry_hash](../../src/ledger_api/ledger/hash_chain.py). Follow [verify_entries](../../src/ledger_api/ledger/verification.py) to see checks for sequence, previous digest and stored fields.
4. Run `python -m pytest -q tests/test_hash_chain.py tests/integrity/test_final_integrity.py`. All ten cases passed here. The integrity suite exercises inconsistent links, entry ordering and a transaction without postings. This is a prepared walkthrough. Team attendance and individual teach-backs require a separate record.

## Contributions and review evidence

Local non-merge history and note frontmatter at the base provide independent evidence of implementation and authorship.

| Member | Non-merge commits | Example commit | Authored note | Authored merged PR |
|---|---:|---|---|---|
| BharathVikas-T | 30 | `947d3a6` | [[ai-session-concurrency-timeout]] | #61 |
| Vishwa-Pradyumna | 14 | `75b47c6` | [[ai-session-ui-design]] | #50 |
| haneeshreddy9 | 13 | `a73bbbc` | [[ai-session-phase5-security]] | #52 |
| Srikar-V06 | 10 | `f22dbb0` | [[ai-session-phase5-browser]] | #51 |

## What failed and what remains open

- **Reviews and issues.** A read-only GitHub query of merged PRs returned zero formal review records and zero closing-issue references. The all-states issue query returned only #12, database and ledger design. PR authorship establishes contribution. Formal peer review, teach-backs and issue-per-work-item coverage remain unverified.
- **Stage evidence.** The vault contains [[stage-three-review]]. Dedicated Stage 1, 2 and 4 review notes were absent. The plan assigns the Stage 4 review to Bharath. The available skill records establish individual evaluations, with gaps in the historical stage-by-stage record.
- **Vault audit.** All ten ADRs and five skills cite an existing note. The brain, skill and schema validators passed. The log has no explicit note-name reference for [[ai-session-phase4-api-docs]], [[ai-session-dev-planning-ci]] or [[ai-session-phase2-brain-refine]]. Earlier entries describe some work by topic, so the authors should confirm the links before treating the historical log as complete.
- **Specifications.** [[ai-session-concurrency-timeout]] describes the change to a 30-second SQLite writer wait. FR-3.5 specifies five seconds, and NFR-3's standard workload also assumes five seconds. Reconcile the decision and verify the forced-timeout rollback path before claiming conformance.
- **Publication.** The hosted workflows trigger on pushes and pull requests. CI for the local documentation changes, approval of the release candidate, tagging and publication remain outstanding.
