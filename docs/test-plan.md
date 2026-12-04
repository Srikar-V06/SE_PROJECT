# Test Plan

See the [Submission 3 testing report](testing.md) for the current case
inventory, execution results and skill evaluations.

## Phase 5 browser verification

From the project environment install Playwright with `python -m pip install playwright`,
then run `python -m playwright install chromium` and
`python -m pytest -q tests/browser/wallet_browser.py`. Set `BROWSER_CHANNEL=msedge`
to use an installed Microsoft Edge. Each case starts a loopback server with a
fresh temporary database. At base ac7ceed on Windows, both 1280 px and 360 px
passed registration, login, wallet creation, funding, duplicate submit while
pending, retry after a lost committed response, history, reversal, reconciliation
and logout. The backend suite passed 89 cases and Node passed two money tests.

## Objective

Verify all functional and non-functional requirements using automated
unit, integration, system, security and regression tests.

## Test Environment

- Python 3.11 or later.
- Pytest.
- FastAPI TestClient.
- Temporary file-backed SQLite database.
- Test-only credentials and deterministic provider fakes.
- No access to production data.

Every database-dependent test must initialize a fresh isolated database
using the migrations. Pytest temporary-directory fixtures will be used.

## Requirements Mapping

| Requirement | Test coverage | Phase |
|---|---|---|
| TQ-1 | Money arithmetic, double-entry balance, hashing and token validation | 3 |
| TQ-2 | Atomic commit, rollback, ownership and session lifecycle | 4 |
| TQ-3 | Complete API and browser workflows | 5 |
| TQ-4 | Negative, security and concurrency checks | 4-5 |
| TQ-5 | Exact integer monetary representation | 3-5 |
| TQ-6 | CI, isolated tests, regression tests and skill evaluations | 3-6 |

## Unit Tests

- Exact minor-unit arithmetic.
- Invalid monetary input rejection.
- Password hashing and verification.
- Token digest and expiration.
- Ledger hash calculation.
- Database constraints and immutability triggers.

## Integration Tests

- Successful wallet funding and transfers.
- Atomic rollback after a controlled failure.
- Idempotent response replay.
- Reversal restrictions.
- Ownership and session checks.

## System Tests

- Register and log in.
- Create a wallet.
- Admin funds a wallet.
- Perform a transfer and retry it safely.
- View transaction history.
- Reverse a transaction.
- Reconcile the ledger.
- Log out.

`tests/system/test_financial_lifecycle.py` exercises the complete authenticated
API lifecycle, including a replayed transfer, transaction details, wallet
history, reversal, clean reconciliation, final balances and logout revocation.
The browser equivalent is covered separately by `tests/browser/wallet_browser.py`.

## Security Test Plan

These tests are performed only against the isolated test application.

| Test | Expected result |
|---|---|
| Missing or invalid session | 401 |
| Expired or revoked session | 401 |
| USER requests ADMIN operation | 403 |
| Non-owner reads protected wallet | 404 |
| Invalid request fields | 400 |
| Invalid login credentials | Generic 401 |
| Password or token exposure in responses or logs | No exposure |
| UI receives user-supplied text | Displayed safely as text |

## Concurrency Tests

- Verify financial correctness with concurrent requests.
- Verify wallet balances never become negative.
- Verify duplicate requests produce at most one transaction.
- Verify reconciliation remains consistent during writes.

## Regression Tests

Every significant corrected defect must have a regression test.
Track the observed behavior, fix and regression case in the [defect log](defects.md).

### Phase 6 final integrity checks

`tests/integrity/test_final_integrity.py` corrupts isolated database copies to
verify detection of a broken previous-hash pointer and a gap in sequential
ledger entry IDs. It also verifies reconciliation reports a transaction with
no postings. Existing Phase 5 tests cover altered hashes/amounts, unbalanced
transactions and cached-balance mismatches.

### Phase 4 integration coverage

| Scenario | Pytest module under `tests/` |
|---|---|
| Funding and transfers, insufficient funds, currency mismatch, changed body, concurrent same-key transfer with exactly one posting | `test_wallet_operations_api.py` |
| Injected failure after posting, rollback and retry, malformed IDs and keys, same key across callers, replay before expiry and fresh posting at expiry using a fake clock | `test_financial_integration.py` |
| Reversal replay, repeated reversal, reversal of a reversal, overdraw and admin authorization | `test_reversals.py` |
| Participant-only transaction details and wallet-scoped ledger queries | `test_ledger_reads.py` |
| Session expiry and logout revocation | `test_auth_wallets.py` |

The service-level same-key race test landed in PR #40 ahead of the transfer
endpoint in PR #42. PR #43 added the HTTP race test against the completed endpoint.

## Performance Tests

`tests/performance/test_performance_and_durability.py` verifies committed
state after reopening SQLite. To measure NFR-1 and NFR-2, run
`$env:RUN_PERFORMANCE="1"; python -m pytest -q -s tests/performance` in
PowerShell (or `RUN_PERFORMANCE=1 python -m pytest -q -s tests/performance` in
POSIX shells). It reports transfer and wallet-read p95 latency under 10
concurrent clients and reconciliation time for a valid 10,000-entry ledger.
The local machine and OS are part of the measurement evidence; opt-in timings
are excluded from ordinary CI because shared runners add noise.

## CI Requirements

Every push and pull request must run:

- Build
- Lint
- Automated tests
- Secret scanning
- Brain validation
- Skill validation

The Python test job runs on `ubuntu-latest`, `windows-latest` and `macos-latest`.
Coverage XML is uploaded from Linux only. Every CI job is a hard failure; the
brain schema audit no longer uses `continue-on-error`.

## Test Status

The suite now includes Phase 5 browser, API system, reconciliation mismatch,
security-boundary, 50-client concurrency, restart durability and opt-in
performance tests. The local Windows timing run exceeded the NFR-1 p95 targets;
10,000-entry reconciliation and restart durability passed. Check the current
GitHub Actions matrix before reporting Windows, macOS and Linux verification.
Phase 5 system, security, concurrency and performance coverage is present in
the repository. Performance timing tests are opt-in; their last local Windows
run exceeded the NFR-1 transfer and wallet-read latency limits, while
10,000-entry reconciliation and restart durability passed. Platform matrix
results must be confirmed from CI before recording cross-platform verification.

## References

- [SRS](SRS.pdf)
- [[testing-strategy]]
- [[github-actions]]

## Additional verification required by Final Project Plan v2

| Test area | Requirement |
|---|---|
| Financial request integer boundary validation | TQ-5, NFR-16 |
| Idempotency expiry and replay | FR-2.8, NFR-18 | `tests/test_idempotency.py` |
| Concurrent identical requests | FR-3.4 | `tests/test_idempotency.py` |
| Ledger integrity detection | AC-4.3 |
| Reconciliation mismatch detection | AC-5.2 |
| Restart durability | NFR-7 |
| JavaScript integer conversion | TQ-5 |
| Responsive UI at 360 pixels | FR-7, NFR-22 |
| Cross-platform verification | NFR-22 |
| JSON error format | NFR-19 |
| UI lint | NFR-21 |

## Phase 3 test results

The merged Phase 3 unit testing and CI work in PRs #29-32
reported 45 passing tests and 86% code coverage.

These figures are historical Phase 3 results, not the current suite total.

## Phase 4 idempotency verification

PR #40 adds coverage for canonical request
hashing, successful response replay, mismatched-key conflicts, expiration,
rollback on action failure, concurrent identical requests, key validation
and the 24-hour minimum retention period. The branch also verifies that
`IDEMPOTENCY_KEY_REUSED` uses the shared JSON error shape and HTTP 409.

PRs #41 and #42 merged the funding and transfer API integration. The local
`test/phase4-wallet-operations` follow-up adds direct endpoint coverage for
admin funding and replay, transfer ownership, self-transfer rejection,
currency mismatch, insufficient funds and concurrent identical retries.

The full local suite passed with 62 tests. Ruff, brain validation, skill
validation, brain schema audit, Python compilation and a wheel build using
`--no-isolation` passed. The normal isolated build in `scripts/local_check.py`
could not download `setuptools` because DNS/network access was unavailable;
the PR #42 GitHub build check passed. API tests exposed that service-level
`VALIDATION_ERROR` exceptions were returned as HTTP 500; the follow-up maps
them to HTTP 400, and the self-transfer API test now covers that response.
