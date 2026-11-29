# Phase 6 presenter script

Run from the repository root in the project virtual environment with the development
requirements installed. The API rehearsal also needs `curl` on PATH. Each command
creates a fresh SQLite database and synthetic accounts, so the three runs have
independent balances. All API amounts below are USD minor units.

## 1. Follow a payment from registration to logout (FR-1 through FR-6)

```console
python -m pytest -q -s tests/demo/final_demo.py
```

| When this appears | What to show the audience |
|---|---|
| Registration, login and wallet creation | Alice and Bob each create a USD wallet. A third identity gets the ADMIN role through the trusted local CLI and funds Alice with 10000. |
| Two successful transfer responses | Alice sends 2000 to Bob. The retry uses the same key and payload and returns the same transaction ID. |
| Competing requests return 201 and 422 | Two distinct requests each try to spend 6000 of the remaining 8000. Only one posts. |
| Wallet history and transaction details | Alice has three entries for funding, the first transfer and the winning concurrent spend. The original transfer appears once. SQLite rejects an attempt to delete a posted entry. |
| Reversal returns 201, then 409 | The admin reverses the original 2000 transfer. A second intended reversal with a fresh key returns ALREADY_REVERSED. |
| Reconciliation and logout | Four transactions produce eight entries. The report passes, Alice has 4000 and Bob has 6000. Each revoked session receives 401 on its next authenticated read. |

For the architecture walkthrough, follow `POST /transfers` from
`src/ledger_api/routes.py` into `services/wallet_operations.py` and
`services/ledger_posting.py`. The service coordinates the SQLite write transaction.
Repositories persist the receipt, ledger entries, balances and idempotency record.

## 2. Show the same workflow in the browser (FR-7)

For a projected, step-through demonstration on Windows with Chrome installed,
install Playwright in the virtual environment and run the desktop journey:

```powershell
python -m pip install playwright
$env:BROWSER_CHANNEL = 'chrome'
$env:PWDEBUG = '1'
python -m pytest -q -s 'tests/browser/wallet_browser.py::test_wallet_journey[1280]'
Remove-Item Env:PWDEBUG
```

Use **Step over** in Playwright Inspector to advance through registration,
wallet creation and the role-specific controls. Point out the funding receipt
for 10.00 and the 2.50 transfer. The first transfer response is deliberately
interrupted after posting. **Retry same request** recovers the receipt. Show
the matching history item, reversal, reconciliation report (three transactions,
six entries) and return to the login form on logout. Use **Resume** to finish.

For an unattended desktop and 360-pixel rehearsal, run
`python -m pytest -q tests/browser/wallet_browser.py` with the inspector off.
With bundled Chromium, leave `BROWSER_CHANNEL` unset and run
`python -m playwright install chromium` once.

## 3. Run the product skill (SK-5)

```console
python skills/simulate-transfer/scripts/simulate.py
```

Read out the replay, concurrent transfers and owner-access checks. This scenario
ends before reversal, so its passing report covers six entries and its final
balances are A = 2000 and B = 8000. During the team rehearsal, have a teammate
explain the difference from the eight-entry API run before recording attendance.
