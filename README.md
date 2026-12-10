# Financial Ledger & Digital Wallet API

**Team Code Vibers:** Bharath (BT2024073), Pradyumna (BT2024157), Srikar (BT2024081), Haneesh (BT2024126)

## Short Description about the project
A backend for a digital wallet with a tamper-evident, double-entry ledger.
It supports idempotent transfers, safe concurrent balance updates, reversals and an administrative reconciliation check. Money is stored as integer minor units, and the database is SQLite.

## Status hi

Phase 5 - Advanced Features and Testing, with Phase 6 review work in progress.

Implemented functionality includes:

- User authentication and session management.
- Wallet creation and balance retrieval.
- Atomic double-entry transaction posting.
- Ledger hash-chain verification.
- Idempotent wallet funding and transfers.
- Administrative transaction reversals.
- Authorized transaction and ledger history APIs.
- Browser registration, login and wallet dashboard.
- Automated integration, regression and lint checks.

Administrative reconciliation and browser financial workflows are implemented.
Phase 5 includes system, security, concurrency, performance and durability tests.
The recorded local Windows performance run exceeded the NFR-1 transfer and
wallet-read latency limits; see [the test plan](docs/test-plan.md) for details.

## Repository layout
- `brain/`: team knowledge base (Obsidian vault, PARA folders)
- `skills/`: agent skills (`SKILL.md` folders)
- `docs/`: SRS, design, test plan, ADRs
- `tests/`: automated tests (added in Phase 3)
- `scripts/`: validators and helper scripts
- `.github/`: CI workflow and Issue/PR templates
- `AGENTS.md`: rules for the brain and for AI assistants

## How to contribute
1. Create or pick an Issue.
2. Branch from `main` (`feat/...`, `docs/...`, `fix/...`).
3. Open a PR with the template filled in.
4. Get one review and a green CI.
5. Merge.

## Backend foundation

The Phase 3 backend package uses Python 3.11 or later and the Python
standard library. Install it from the repository root and initialize a
SQLite database with:

```powershell
python -m pip install -e .
python -c "from ledger_api.db import SQLiteDatabase; SQLiteDatabase('data/ledger.sqlite3').initialize()"
```

The database provider enables WAL, foreign keys, a 30-second busy timeout
and FULL synchronous mode. Financial writes should use
`SQLiteDatabase.write_transaction()` and pass its connection to every
repository participating in the operation.

## Run the API and provision administrators

From the repository root, install the project with `python -m pip install -e .`.
Run `python -m uvicorn ledger_api.main:app --host 127.0.0.1` and open
`http://127.0.0.1:8000/app/` or the interactive API at `/docs`.
Startup applies migrations to `data/ledger.sqlite3`. To use a different
database, set `LEDGER_DB_PATH` to the same absolute path for both the API and CLI.

Run the following commands locally with access to that database:

```powershell
python -m app.cli create-admin --email admin@example.org --name "Administrator"
python -m app.cli grant-admin --email existing-user@example.org
```

Creation prompts for a password without echoing it. Grant promotes an
existing account. Public registration creates a USER. Login returns a bearer
token valid for 30 minutes. Send it in the Authorization header as
`Bearer <token>`. Logout revokes that session.

## Documentation

### Submission 2 · Design

- [Design document and diagrams](docs/architecture.md)
- [Architecture Decision Records](docs/adr/)
- [Brain refine](skills/brain/brain-refine/SKILL.md), [brain query](skills/brain/brain-query/SKILL.md) and [local check](skills/local-check/SKILL.md)
- [Obsidian vault index](brain/index.md), [activity log](brain/log.md) and [Stage 2 review](brain/projects/stage-two-review.md)

### Submission 3 · Testing

- [Automated suite](tests/) and [testing plan, cases and execution results](docs/testing.md)
- [Simulate transfer skill](skills/simulate-transfer/SKILL.md) and [skill evaluation results](docs/testing.md#skill-evaluations)
- [Defect log](docs/defects.md) and [requirements traceability](docs/traceability.md)
- [Stage 3 review](brain/projects/stage-three-review.md), [vault index](brain/index.md) and [activity log](brain/log.md)

### Project guides

- [User Guide](docs/user-guide.md)
- [Developer Guide](docs/developer-guide.md)
- [API Specification](docs/openapi.yaml)
- [Test Plan](docs/test-plan.md)
