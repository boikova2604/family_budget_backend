"""Transaction router for managing budget transactions."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Query, Request, status

from config import app_cfg
from database.dependencies import DbSession
from dependencies import get_current_user
from routers.transaction.actions import (
    _create_transaction,
    _delete_transaction,
    _get_transaction_by_id,
    _get_transaction_summary,
    _get_transactions,
    _update_transaction,
)
from routers.transaction.schemas import (
    TransactionCreate,
    TransactionFilter,
    TransactionListResponse,
    TransactionResponse,
    TransactionSummaryResponse,
    TransactionUpdate,
)
from utils.responses import api_responses

router = APIRouter()


@router.post(
    "/",
    responses=api_responses(TransactionResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_transaction(
    body: dict, session: DbSession, request: Request
) -> TransactionResponse:
    """Create a new transaction for the current user."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    
    # Parse the transaction create data manually
    from routers.transaction.schemas import TransactionCreate
    try:
        create_data = TransactionCreate(**body)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid transaction data: {str(e)}"
        )
    
    return await _create_transaction(create_data, user_id, session)


@router.get(
    "/",
    responses=api_responses(TransactionListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_transactions(
    session: DbSession,
    request: Request,
    category_id: UUID | None = Query(None, description="Filter by category ID"),
    start_date: datetime | None = Query(None, description="Start date filter"),
    end_date: datetime | None = Query(None, description="End date filter"),
    min_amount: Decimal | None = Query(None, ge=0, description="Minimum amount"),
    max_amount: Decimal | None = Query(None, ge=0, description="Maximum amount"),
    limit: int = Query(
        app_cfg.default_page_limit,
        ge=1,
        le=app_cfg.max_page_limit,
        description="Maximum results",
    ),
    offset: int = Query(0, ge=0, description="Pagination offset"),
) -> TransactionListResponse:
    """Get all transactions for the current user with optional filters."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)

    filters = TransactionFilter(
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        limit=limit,
        offset=offset,
    )
    return await _get_transactions(user_id, session, filters)


@router.get(
    "/summary",
    responses=api_responses(TransactionSummaryResponse),
    status_code=status.HTTP_200_OK,
)
async def get_transaction_summary(
    session: DbSession,
    request: Request,
    start_date: datetime | None = Query(None, description="Start date filter"),
    end_date: datetime | None = Query(None, description="End date filter"),
) -> TransactionSummaryResponse:
    """Get transaction summary (income, expense, balance) for the current user."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _get_transaction_summary(user_id, session, start_date, end_date)


@router.get(
    "/{transaction_id}",
    responses=api_responses(TransactionResponse),
    status_code=status.HTTP_200_OK,
)
async def get_transaction(
    transaction_id: UUID, session: DbSession, request: Request
) -> TransactionResponse:
    """Get a specific transaction by ID."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _get_transaction_by_id(transaction_id, user_id, session)


@router.put(
    "/{transaction_id}",
    responses=api_responses(TransactionResponse),
    status_code=status.HTTP_200_OK,
)
async def update_transaction(
    transaction_id: UUID,
    body: TransactionUpdate,
    session: DbSession,
    request: Request,
) -> TransactionResponse:
    """Update a transaction."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _update_transaction(transaction_id, body, user_id, session)


@router.delete(
    "/{transaction_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_transaction(
    transaction_id: UUID, session: DbSession, request: Request
) -> None:
    """Delete a transaction."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    await _delete_transaction(transaction_id, user_id, session)
