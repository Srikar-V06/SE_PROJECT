# System Architecture

## Overview

The Financial Ledger and Digital Wallet API follows a layered
architecture using FastAPI, Python and SQLite. The system provides
authenticated wallet management, idempotent transfers, an immutable
ledger and reconciliation.

## Layered Architecture

```mermaid
flowchart TD
    UI[Web UI] --> API[FastAPI API Layer]
    API --> S[Service Layer]
    S --> R[Repository Layer]
    R --> DB[(SQLite Database)]
    S --> P[Provider Interfaces]
    R --> P
```

## Layer Responsibilities

| Layer | Responsibility |
|---|---|
| UI | Registration, login, wallets, transfers, history and admin operations |
| API | Request validation, authentication and HTTP responses |
| Service | Business rules, transaction processing and authorization |
| Repository | Parameterized SQL queries and data persistence |
| SQLite | Storage, constraints, transactions and immutability triggers |

## Service Components

- Auth and Session Service: User registration, login, session validation,
  expiration and logout.
- Wallet Service: Wallet creation, retrieval and balance management.
- Transfer Service: Validation and execution of wallet transfers.
- Ledger Service: Double-entry posting, reversals and hash chain management.
- Idempotency Service: Prevention of duplicate financial operations.
- Reconciliation Service: Verification of ledger and wallet consistency.

## Provider Interfaces

The database, clock, UUID generator and secure token generator are
accessed through provider interfaces. This allows production
implementations to be replaced with deterministic test fakes.

See [Provider Interfaces](design/provider-interfaces.md).

## Transaction Management

Financial writes execute inside a single SQLite transaction using
BEGIN IMMEDIATE. Ledger entries, wallet balances and idempotency
records are committed together. Any failure rolls back the operation.

SQLite uses WAL mode, foreign key enforcement, a 30-second busy
timeout and FULL synchronous mode. The default wait was raised in PR #61.
FR-3.5 specifies five seconds. Release evidence tracks this discrepancy.

Reconciliation opens a read transaction and loads transactions, wallets,
treasuries and entries from the same WAL snapshot. A concurrent transfer can
commit while the report is reading. The report checks the copied rows after
closing the connection. See [ADR-007](adr/ADR-007.md).

## Authentication and Authorization

Passwords are hashed using Argon2id. Successful login issues an
opaque bearer token with a 30-minute expiration period.

Only the SHA-256 digest of the token is stored in the database.
Protected endpoints validate the session and enforce role and
ownership restrictions before performing operations.

## Related Requirements

C-1, C-2, C-3, C-4, C-5, C-6, C-7,
FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7.

## References

### Submission 2 design artifacts

| Artifact | What it covers |
|---|---|
| [UML component relationships](design/component-diagram.md) | API router, services, repositories and providers |
| [UML login sequence](design/login-session-sequence.md) | Credential verification, session issuance and revocation |
| [UML transfer sequence](design/transfer-sequence.md) | Ownership, idempotency, atomic posting and replay |
| [Database ER diagram](design/er-diagram.md) and [SQL schema](schema.sql) | The seven entities, their keys, cardinalities and constraints |
| [OpenAPI contract](openapi.yaml) and [UI design](ui-design.md) | API permissions, errors and the wallet interface |
| [Architecture decisions](adr/) | SQLite durability, exact money, ledger integrity, authorization and other design decisions with brain citations |
| [Traceability matrix](traceability-matrix.md) | Requirements and their design, test and review evidence |

- [Hash Chain Design](design/hash-chain.md)
- [[rest-api-design]]
- [[sqlite-acid-wal]]
