# Submission 3 · Testing

## Test plan

Verify wallet setup, transfers and idempotency, concurrent writes, ledger
integrity and reconciliation (FR-1 through FR-5). Exercise ordinary user and
administrator permissions, invalid inputs and the browser workflow as
separate layers. The [original test plan](test-plan.md) describes the strategy
and the [traceability matrix](traceability.md) maps the individual requirements
to tests and design evidence.

Database-dependent cases use [pytest fixtures](../tests/conftest.py) with
fresh, migrated SQLite files and synthetic accounts. Tests use a fake clock
for time-based behavior and inject a storage failure to check rollback. The
browser and API rehearsal use a temporary localhost server and database.

## Test cases

| Level and scope | Automated evidence | Expected result |
|---|---|---|
| Unit · amounts, tokens and chain | [Money](../tests/test_money.py), [authentication](../tests/test_auth_unit.py), [hash chain](../tests/test_hash_chain.py) | Exact minor-unit arithmetic, verifiable token digests, valid expiry checks and deterministic hashes |
| System · FR-1 through FR-5 | [Financial lifecycle](../tests/system/test_financial_lifecycle.py), [concurrent transfers](../tests/concurrency/test_wallet_write_load.py) | Create and fund wallets, replay the same transfer once, serialize competing writes, reverse the transfer, and reconcile successfully |
| Integration · FR-2 and FR-3 | [Financial integration](../tests/test_financial_integration.py) | Expired keys can be reused. An injected storage failure rolls back. A held writer lock returns `503 DB_BUSY`, leaves stored state unchanged, and allows one posting on retry |
| Integration · FR-4 and FR-5 | [Reversals](../tests/test_reversals.py), [chain integrity](../tests/integrity/test_final_integrity.py), [reconciliation](../tests/test_reconciliation.py) | Reject prohibited reversals, detect broken chains and inconsistent balances, and reconcile from one consistent read snapshot |
| Negative cases | [API validation](../tests/test_error_responses.py), [wallet operations](../tests/test_wallet_operations_api.py) | Reject malformed input, duplicate intents with different payloads, cross-currency transfers and insufficient balances with the documented responses |
| Security and authorization · FR-6 | [Security boundaries](../tests/security/test_security_boundaries.py), [sessions and wallets](../tests/test_auth_wallets.py), [ledger reads](../tests/test_ledger_reads.py) | Reject supplied identity and role fields, enforce administrator permissions, conceal other users' resources, and reject expired or revoked sessions |
| Browser · FR-7 and exact money | [Browser journey](../tests/browser/wallet_browser.py), [JavaScript money](../tests/money.test.mjs) | Desktop and 360 px journeys preserve role, retry and ledger behavior. Decimal inputs convert to integer minor units exactly |

## Execution results

Recorded December 4, 2026, on Windows 11 with Python 3.12.6 and Microsoft Edge.
The base commit was `699df86` with the Submission 3 changes applied.

| Command | Observed result |
|---|---|
| `python -m pytest -q` through local-check | 101 passed, two opt-in performance cases skipped |
| `python scripts/local_check.py --browser` with `BROWSER_CHANNEL=msedge` | SQL binding, build, Ruff, pytest, desktop and 360 px browser tests, startup and health passed |
| `python -m pytest -q -s tests/demo/final_demo.py` | One passed. The API rehearsal recorded one winning competing spend, a rejected second reversal, and reconciliation PASS across four transactions and eight entries |
| `node --test tests/money.test.mjs` | Both money conversion tests passed |

From the repository root, create a virtual environment and install
`requirements.txt`. For the browser cases, install `playwright` with pip
and run `python -m playwright install chromium`. Leave `BROWSER_CHANNEL`
unset to use the installed Playwright Chromium, or set it to `msedge` to
use a local Edge installation. The API rehearsal also requires cURL on PATH.

## Skill evaluations

| Skill | Evaluation and result |
|---|---|
| [simulate-transfer](../skills/simulate-transfer/SKILL.md) | **PASS on this submission.** `python skills/simulate-transfer/scripts/simulate.py` passed all 12 checks. The same key returned the original receipt. Of two competing spends, one posted and one returned `422 INSUFFICIENT_FUNDS`. The foreign wallet read returned 404. Reconciliation passed with six entries and final synthetic USD balances of 2,000 and 8,000 minor units. |
| [local-check](../skills/local-check/SKILL.md) | **PASS on this submission.** Build, lint, tests, startup and health passed with the optional desktop and mobile browser checks enabled. |
| [brain-query](../skills/brain/brain-query/SKILL.md) | Prior evaluation passed the session question and distinguished an SRS requirement from Argon2id research recommendations. [Evaluation record](skill-evals/brain-query.md) |
| [brain-refine](../skills/brain/brain-refine/SKILL.md) | Prior evaluation passed for index and schema audit and reported then-incomplete notes for the owners. The current vault passed the brain, skill and schema validators. [Evaluation record](skill-evals/brain-refine.md) |
| [brain-ingest](../skills/brain-ingest/SKILL.md) | Prior release evaluation ingested a design decision into a temporary vault with schema, links, index and log checks. [Evidence](../brain/projects/ai-session-phase6-release.md) |

## Outstanding verification

Two performance cases are opt-in and were skipped in this run. Recorded Windows
latency exceeded the SRS targets, while the separate macOS run met them. The
forced-lock test uses a 50 ms override and checks the failure path. The
five-second SRS timeout and the 50-request workload at that setting remain
open against the current 30-second default. See the
[defect log](defects.md) and [Stage 3 review](../brain/projects/stage-three-review.md).
