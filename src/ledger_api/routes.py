"""Authentication and wallet HTTP endpoints."""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from ledger_api.auth import (
    AuthService,
    Credentials,
    Forbidden,
    Principal,
    Registration,
    Unauthenticated,
    User,
    WalletExists,
    timestamp,
)
from ledger_api.domain.errors import NotFoundError, ValidationError
from ledger_api.repositories.accounts import AccountRepository
from ledger_api.repositories.sessions import SessionRepository
from ledger_api.repositories.wallets import WalletRepository
from ledger_api.services.ledger_reads import LedgerReads
from ledger_api.services.reconciliation import ReconciliationReport, reconcile
from ledger_api.services.reversals import ReversalService
from ledger_api.services.wallet_operations import WalletOperations


async def validate_request_fields(request: Request) -> None:
    route = request.scope["route"].dependant
    allowed = {field.alias for field in route.query_params}
    for name in request.query_params:
        if name not in allowed or len(request.query_params.getlist(name)) != 1:
            raise ValidationError("Unexpected or repeated query field")
    if not route.body_params:
        async for chunk in request.stream():
            if chunk:
                raise ValidationError("Unexpected request body")
    if len(request.headers.getlist("idempotency-key")) > 1:
        raise ValidationError("Repeated Idempotency-Key")


router = APIRouter(dependencies=[Depends(validate_request_fields)])


def service(request: Request) -> AuthService:
    return request.app.state.auth


Service = Annotated[AuthService, Depends(service)]
Bearer = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


def current_user(auth: Service, bearer: Bearer, request: Request) -> Principal:
    if bearer is None or len(request.headers.getlist("authorization")) != 1:
        raise Unauthenticated()
    return auth.authenticate(bearer.credentials)


Caller = Annotated[Principal, Depends(current_user)]


def require_admin(caller: Caller) -> Principal:
    if caller.user.role != "ADMIN":
        raise Forbidden("Administrator role required")
    return caller


Administrator = Annotated[Principal, Depends(require_admin)]
IdempotencyKey = Annotated[
    str, Header(alias="Idempotency-Key", min_length=1, max_length=128)
]


class WalletRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    currency: Literal["INR", "USD"]


class Wallet(WalletRequest):
    model_config = ConfigDict(extra="ignore")
    wallet_id: str
    user_id: str
    balance_minor: int
    created_at: str


class FundingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount_minor: int = Field(strict=True, ge=1, le=10**12)
    description: str | None = None


class TransferRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sender_wallet_id: UUID
    recipient_wallet_id: UUID
    amount_minor: int = Field(strict=True, ge=1, le=10**12)
    description: str | None = None

class ReversalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str | None = None

class LedgerEntryResponse(BaseModel):
    entry_id: int
    transaction_id: str
    account_id: str
    direction: Literal["DEBIT", "CREDIT"]
    amount_minor: int
    currency: Literal["INR", "USD"]
    prev_hash: str
    entry_hash: str
    created_at: str

class LedgerPage(BaseModel):
    entries: list[LedgerEntryResponse]
    limit: int
    offset: int


class TransactionResponse(BaseModel):
    transaction_id: str
    type: Literal["FUNDING", "TRANSFER", "REVERSAL"]
    reversal_of_transaction_id: str | None
    description: str | None
    created_at: str
    entries: list[LedgerEntryResponse]


@router.post("/auth/register", status_code=201)
def register(data: Registration, auth: Service) -> User:
    return auth.register(data)


@router.get("/admin/reconciliation")
def get_reconciliation(caller: Administrator, auth: Service) -> ReconciliationReport:
    return reconcile(auth.db, auth.clock)


@router.post("/auth/login")
def login(data: Credentials, auth: Service, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return auth.login(data)


@router.get("/auth/me")
def me(caller: Caller) -> User:
    return caller.user


@router.post("/auth/logout")
def logout(caller: Caller, auth: Service):
    with auth.db.write_transaction() as conn:
        SessionRepository(conn).revoke(caller.session_id, timestamp(auth.clock.now()))
    return {"message": "Session revoked"}


@router.post("/users/{user_id}/wallets", status_code=201)
def create_wallet(
    user_id: UUID, data: WalletRequest, caller: Caller, auth: Service
) -> Wallet:
    owner = caller.user.user_id
    if str(user_id) != owner:
        raise Forbidden("Wallet creation requires the caller's own user ID")
    with auth.db.write_transaction() as conn:
        wallets = WalletRepository(conn)
        if wallets.get_for_user(owner, data.currency):
            raise WalletExists("Wallet already exists for this currency")
        account_id = auth.ids.new_id()
        wallet_id = auth.ids.new_id()
        created = timestamp(auth.clock.now())
        AccountRepository(conn).create(account_id, "WALLET", data.currency, created)
        wallets.create(wallet_id, owner, account_id, data.currency, created)
        return Wallet(**dict(wallets.get(wallet_id)))


@router.get("/users/me/wallets")
def list_wallets(caller: Caller, auth: Service) -> list[Wallet]:
    with auth.db.connection() as conn:
        rows = WalletRepository(conn).list_for_user(caller.user.user_id)
        return [Wallet(**dict(row)) for row in rows]


@router.get("/wallets/{wallet_id}")
def get_wallet(wallet_id: UUID, caller: Caller, auth: Service) -> Wallet:
    with auth.db.connection() as conn:
        row = WalletRepository(conn).get(str(wallet_id))
        if row["user_id"] != caller.user.user_id and caller.user.role != "ADMIN":
            raise NotFoundError("wallet not found")
        return Wallet(**dict(row))


@router.post(
    "/wallets/{wallet_id}/fund", status_code=201, response_model=TransactionResponse
)
def fund_wallet(
    wallet_id: UUID,
    data: FundingRequest,
    caller: Administrator,
    key: IdempotencyKey,
    auth: Service,
    response: Response,
) -> TransactionResponse:
    result = WalletOperations(auth.db, auth.clock, auth.ids).fund(
        actor_user_id=caller.user.user_id,
        wallet_id=str(wallet_id),
        key=key,
        amount_minor=data.amount_minor,
        description=data.description,
    )
    if result.replayed:
        response.headers["Idempotent-Replayed"] = "true"
    response.status_code = result.status_code
    return result.body


@router.post("/transfers", status_code=201, response_model=TransactionResponse)
def transfer_funds(
    data: TransferRequest,
    caller: Caller,
    key: IdempotencyKey,
    auth: Service,
    response: Response,
) -> TransactionResponse:
    result = WalletOperations(auth.db, auth.clock, auth.ids).transfer(
        actor_user_id=caller.user.user_id,
        sender_wallet_id=str(data.sender_wallet_id),
        recipient_wallet_id=str(data.recipient_wallet_id),
        key=key,
        amount_minor=data.amount_minor,
        description=data.description,
    )
    if result.replayed:
        response.headers["Idempotent-Replayed"] = "true"
    response.status_code = result.status_code
    return result.body


@router.post(
    "/transactions/{transaction_id}/reverse",
    status_code=201,
    response_model=TransactionResponse,
)
def reverse_transaction(
    transaction_id: UUID,
    caller: Administrator,
    key: IdempotencyKey,
    auth: Service,
    response: Response,
    data: ReversalRequest | None = None,
) -> TransactionResponse:
    result = ReversalService(
        auth.db,
        auth.clock,
        auth.ids,
    ).reverse(
        actor_user_id=caller.user.user_id,
        transaction_id=str(transaction_id),
        key=key,
        description=data.description if data is not None else None,
    )

    if result.replayed:
        response.headers["Idempotent-Replayed"] = "true"

    response.status_code = result.status_code
    return result.body


@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse,
)
def get_transaction(
    transaction_id: UUID,
    caller: Caller,
    auth: Service,
) -> TransactionResponse:
    return LedgerReads(auth.db).get_transaction(
        transaction_id=str(transaction_id),
        user_id=caller.user.user_id,
        role=caller.user.role,
    )


@router.get("/ledger-entries", response_model=LedgerPage)
def get_ledger_entries(
    caller: Caller,
    auth: Service,
    wallet_id: UUID | None = None,
    transaction_id: UUID | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2**63 - 1),
) -> LedgerPage:
    return LedgerReads(auth.db).get_entries(
        user_id=caller.user.user_id,
        role=caller.user.role,
        wallet_id=str(wallet_id) if wallet_id is not None else None,
        transaction_id=(
            str(transaction_id)
            if transaction_id is not None
            else None
        ),
        limit=limit,
        offset=offset,
    )


@router.get("/health")
def health():
    return {"status": "ok"}
