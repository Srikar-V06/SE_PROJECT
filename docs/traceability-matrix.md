# Traceability Matrix

SRS version: v2.0

Pending entries represent work that has not yet been implemented
or linked to its GitHub Issue.

| Requirement | Issue | PR | Test | Skill | Brain note |
|---|---|---|---|---|---|
| FR-1 Wallet initialization | Pending | #17, #21, #27 | test_auth_wallets.py | local-check | double-entry-bookkeeping |
| FR-1.5 Admin wallet funding | Issue pending | #41 | `tests/test_wallet_operations_api.py` | local-check | double-entry-bookkeeping, idempotency-keys |
| FR-2 Idempotent transfers | Issue pending | #40, #42, #52 | `tests/test_idempotency.py`, `tests/test_wallet_operations_api.py`, `tests/system/test_financial_lifecycle.py` | simulate-transfer | idempotency-keys |
| FR-3 Concurrency | Issue pending | #40, #42, #53, #52 | `tests/test_database.py`, `tests/test_idempotency.py`, `tests/concurrency/test_wallet_write_load.py` | local-check | race-conditions, sqlite-acid-wal |
| FR-4 Audit trail | #12 (design) | #17, #21, #23, #30, #39, #44, #45, #46 | test_hash_chain.py, test_post_transaction.py, test_reversals.py, test_ledger_reads.py | local-check | double-entry-bookkeeping, hash-chain-integrity |
| FR-5 Reconciliation | Issue pending | #50, #52 | `tests/test_reconciliation.py`, `tests/system/test_financial_lifecycle.py` | simulate-transfer | double-entry-bookkeeping |
| FR-6 Authentication | Pending | #27, #31 | test_auth_wallets.py, test_auth_unit.py | local-check | authentication-sessions |
| FR-7.1, FR-7.2, FR-7.7 Web UI shell | Pending | #28, #UI-PR | test_ui_shell.py; manual browser verification | local-check | ai-session-phase4-ui-shell |
| FR-7.3 to FR-7.6 | Issue pending | #50, #51 | `tests/browser/wallet_browser.py`, `tests/money.test.mjs` | local-check | authentication-sessions |
| NFR-1 to NFR-3 | Issue pending | #53, #57 | `tests/concurrency/test_wallet_write_load.py`, `tests/performance/test_performance_and_durability.py` (NFR-1 exceeded locally; NFR-2 passed locally; NFR-3 50 concurrent writes passed) | simulate-transfer | race-conditions |
| NFR-4 to NFR-8 | Issue pending | #21, #23, #57 | `tests/test_database.py`, `tests/performance/test_performance_and_durability.py` (restart durability passed locally) | local-check | sqlite-acid-wal |
| NFR-9 to NFR-14 | Pending | #27, #31 | test_auth_unit.py, test_auth_wallets.py | local-check | authentication-sessions |
| NFR-15 | Pending | #37 | Local HTTP and HTTPS verification | local-check | authentication-sessions |
| NFR-16 to NFR-19 | Pending | #22, #30, #31 | test_money.py, test_error_responses.py | local-check | integer-minor-units |
| NFR-20 to NFR-23 | Issue pending | #51, #56 | CI test matrix and `tests/browser/wallet_browser.py` | local-check | testing-strategy |
| BR-1 to BR-9 | Pending | #17, #19 | Unit and financial tests | local-check | double-entry-bookkeeping |
| DR-1 to DR-13 | #12 (design) | #17, #21-23 | test_database.py, test_hash_chain.py | local-check | sqlite-acid-wal |
| C-1 to C-8 | Pending | #17, #19, #28 | Architecture and implementation checks | local-check | integer-minor-units |
| A-1 to A-7 | Pending | #19, #27, #28 | Relevant implementation tests | local-check | authentication-sessions |
| SK-1 Brain ingest | Pending | Initial work | Skill evaluation | brain-ingest | second-brain |
| SK-2 Brain refine | Pending | #13, #20 | Brain refine evaluation | brain-refine | second-brain |
| SK-3 Brain query | Pending | #14, #20 | Brain query evaluation | brain-query | agent-skills |
| SK-4 Local check | Pending | #26, #37 | scripts/local_check.py; Phase 3 skill evaluation | local-check | skill-eval-local-check, testing-strategy |
| SK-5 Simulate transfer | Issue pending | #52 | `skills/simulate-transfer/` | simulate-transfer | idempotency-keys |
| SB-1 to SB-3 | Pending | Brain PRs | Brain validators and reviews | brain-refine | second-brain, ai-policy |
| SE-1 to SE-4 | Pending | #17, #19, #26, #28, #35, #36, #37 | Documentation and traceability review | brain-query | rest-api-design |
| TQ-1 Unit testing | Pending | #29-31 | Unit suite | local-check | testing-strategy |
| TQ-2 Integration testing | Pending | #27 (initial) | Authentication and wallet tests; further tests planned | local-check | testing-strategy |
| TQ-3 System testing | Issue pending | #51, #54 | `tests/system/test_financial_lifecycle.py`, `tests/browser/wallet_browser.py` | simulate-transfer | testing-strategy |
| TQ-4 Negative and security testing | Issue pending | #55 | Existing negative tests, `tests/security/test_security_boundaries.py`, `tests/test_reconciliation.py` | local-check | authentication-sessions |
| TQ-5 Money precision | Pending | #30 | test_money.py; UI tests planned | local-check | integer-minor-units |
| TQ-6 CI and regression | Issue pending | #53-#57 | CI matrix and regression suite | local-check | github-actions |
| P-1 to P-3 | Pending | #26, #32, #33, #35, #36, #37 | CI, project records and human review | local-check | ai-policy |
| P-4 | Pending | #37 | Phase 3 run documentation and local HTTPS verification; demo seed planned for Phase 5 | local-check | ai-session-phase3-agents-commands |

## Current verification

The Phase 3 result of 45 tests at 86% coverage below is historical. The current
Phase 5/6 tree includes ledger posting, funding, transfers, reversals,
reconciliation and browser financial workflows. See `docs/test-plan.md` for
current test counts and the outstanding NFR-1 performance result.

## Phase 3 Documentation and Verification

The following documentation and process improvements
were merged through PR #37:

- User and developer guide skeletons.
- Installation, build, lint, test and server commands.
- Administrator creation and grant instructions.
- Local HTTP and HTTPS run modes.
- Local-check v2 with temporary database isolation.
- Updated local-check skill documentation.

### CI verification

| Check | Result |
|---|---|
| Build | PASS |
| Ruff lint | PASS |
| Automated tests | 45 passed |
| Code coverage | 86% |
| Secret scan | PASS |
| Brain validation | PASS |
| Skill validation | PASS |
| Brain schema audit | PASS |

CI evidence:
https://github.com/Srikar-V06/SE_PROJECT/actions/runs/45815381095

The Phase 3 local-check evaluation is recorded in
[[skill-eval-local-check]].

GitHub Issue mappings remain pending where the team has not linked an Issue.
Update each mapping when the related Issue is created and accepted.
