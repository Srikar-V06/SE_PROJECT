# Changelog

## Unreleased · v1.0.0 candidate

Release contents through `eb2f9cb` on 2026-11-29. The [release evidence](brain/projects/ai-session-phase6-release.md) records the outstanding sign-off items.

### Wallet API and ledger

- Register users, issue expiring bearer sessions, revoke sessions on logout and provision administrators through the local CLI. Owners can create and read INR and USD wallets. PRs #21–23 and #27.
- Fund wallets from the treasury and transfer integer minor units in one SQLite write transaction. A retry with the same user, key and payload returns the original receipt. PRs #39–43 and #47.
- Inspect paginated ledger entries and transaction details. Administrators can reverse a transaction through compensating entries. Database triggers preserve posting history, and each entry includes its predecessor's hash. PRs #44–46.
- Reconcile transaction totals, per-currency balances, wallet caches and hash links in a read-only snapshot. Checks identify broken sequences and transactions without postings. PRs #50 and #58.

### Browser and local operation

- The same-origin wallet UI supports login, wallet creation, transfer and retry, history, funding, reversal and reconciliation. Browser tests cover desktop and 360 px layouts. PRs #48, #50, #51 and #60.
- Added stricter request validation, sanitized server logs, a SQL parameter-binding check, test-only demo provisioning and the isolated transfer simulation. PR #52.
- Increased the default SQLite writer wait from five to 30 seconds after intermittent contention in the 50-transfer workload. This differs from SRS v2.0 FR-3.5. PR #61.

### Verification and project records

- Added lifecycle, rollback, cross-user security, concurrency, durability and opt-in performance checks. Hosted CI runs the Python suite on Linux, Windows and macOS. PRs #47 and #53–57.
- Added the SRS, ADRs, design diagrams, guides, OpenAPI contract, Second Brain, five project skills and release traceability. The validation and local-check commands are in [AGENTS.md](AGENTS.md).
