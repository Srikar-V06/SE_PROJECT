# Defect log

Record each significant defect with the observed result, expected result, affected
requirement, fix and a regression test that runs in CI. Keep the entry open until
the fix and its test have merged.

## D-001 · Self-transfer returned HTTP 500

**Fixed in [PR #43](https://github.com/Srikar-V06/SE_PROJECT/pull/43), commit `18da745`.**
A transfer between the same wallet IDs raised a service validation error. The API
returned 500 because the handler lacked a mapping for that error. FR-2 and NFR-19
require HTTP 400 for this invalid request. The fix maps `VALIDATION_ERROR` to 400.

Regression check in [test_wallet_operations_api.py](../tests/test_wallet_operations_api.py)
`test_transfer_permissions_validation_and_concurrent_idempotent_replay` submits a
self-transfer and checks its status. It also checks the final transaction count
and both balances after the subsequent valid transfer.

## D-002 · Global ledger click could reload the page

**Fixed in [PR #65](https://github.com/Srikar-V06/SE_PROJECT/pull/65).**
An old frontend left the ledger blank or submitted the form as a page navigation.
The Admin control now loads the ledger in place and static assets revalidate.
The [desktop and mobile browser journeys](../tests/browser/wallet_browser.py)
verify the successful request, stable URL and populated entry list. Related to FR-4.6 and FR-7.5.

## D-003 · Fresh installs failed in FastAPI telemetry

**Fixed in [PR #68](https://github.com/Srikar-V06/SE_PROJECT/pull/68).**
FastAPI 0.165.1 called OpenTelemetry's logging API with positional arguments
that version 1.46 rejected. Even the health endpoint failed. Project metadata
now constrains OpenTelemetry to versions below 1.46 until compatibility is restored.
The [health endpoint test](../tests/test_health.py) and
[browser journeys](../tests/browser/wallet_browser.py) passed again
on the [fixed CI run](https://github.com/Srikar-V06/SE_PROJECT/actions/runs/47389255255).
Related to TQ-6.

## D-004 · Writer timeout differs from the SRS

**Open.** FR-3.5 specifies a five-second writer wait. The implemented default
is 30 seconds after [PR #61](https://github.com/Srikar-V06/SE_PROJECT/pull/61).
The [forced-lock case](../tests/test_financial_integration.py) uses a 50 ms
override and verifies `503 DB_BUSY`, unchanged balances and posting counts,
and one successful retry. The separate
[load case](../tests/concurrency/test_wallet_write_load.py) uses the implemented
30-second setting. Closing this entry requires aligning the timeout decision
and rerunning the 50-request workload at the agreed setting.
