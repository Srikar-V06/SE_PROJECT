---
name: simulate-transfer
description: Run the isolated wallet API scenario to check transfer replay, concurrent spending, owner authorization and reconciliation.
---

From the repository root with the development dependencies installed, run:

```console
python skills/simulate-transfer/scripts/simulate.py
```

The script seeds two users and an administrator in a fresh temporary SQLite database,
logs in through the API and creates two USD wallets. It funds A with 10000 minor units,
transfers 2000 to B, then replays the same request. Two simultaneous requests each
try to spend 6000. Exactly one should succeed. The other returns INSUFFICIENT_FUNDS.
A cross-owner wallet read must return 404 and reconciliation must pass with six entries.
Final balances should be 2000 and 8000. A failed check exits nonzero.

Record the outcome and any failed step in brain/log.md for SK-5 and AC-SK-3.
The isolation and verification approach follows [[testing-strategy]].
See the [Submission 3 skill evaluation](../../docs/testing.md#skill-evaluations) for observed results.
