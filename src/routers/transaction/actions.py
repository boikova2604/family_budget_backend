"""Business logic actions for Transaction operations."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from config import app_cfg
from routers.auth.dal import UserDAL
from routers.category.dal import CategoryDAL
from routers.transaction.dal import TransactionDAL
from routers.transaction.schemas import (
    TransactionCreate,
    TransactionFilter,
    TransactionListResponse,
    TransactionResponse,
    TransactionSummaryResponse,
    TransactionUpdate,
)
from utils.logger import get_logger

logger = get_logger(__name__)


async def _create_transaction(
    body: TransactionCreate, user_id: UUID, session: AsyncSession
) -> TransactionResponse:
    """Create a new transaction."""
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    category_dal = CategoryDAL(session=session)
    category = await category_dal.get_category_by_id(body.category_id, user_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    transaction_dal = TransactionDAL(session=session)
    transaction = await transaction_dal.create_transaction(
        amount=body.amount,
        category_id=body.category_id,
        user_id=user_id,
        description=body.description,
        transaction_date=body.transaction_date,
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create transaction",
        )

    return TransactionResponse(
        id=transaction.id,
        amount=transaction.amount,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        category_id=transaction.category_id,
        user_id=transaction.user_id,
    )


async def _get_transactions(
    user_id: UUID,
    session: AsyncSession,
    filters: TransactionFilter | None = None,
) -> TransactionListResponse:
    """Get transactions for the user with optional filters."""
    transaction_dal = TransactionDAL(session=session)

    if filters:
        transactions = await transaction_dal.get_transactions_by_user(
            user_id=user_id,
            category_id=filters.category_id,
            start_date=filters.start_date,
            end_date=filters.end_date,
            min_amount=filters.min_amount,
            max_amount=filters.max_amount,
            limit=filters.limit,
            offset=filters.offset,
        )
        total = await transaction_dal.count_transactions_by_user(
            user_id=user_id,
            category_id=filters.category_id,
            start_date=filters.start_date,
            end_date=filters.end_date,
        )
        limit = filters.limit
        offset = filters.offset
    else:
        transactions = await transaction_dal.get_transactions_by_user(user_id=user_id)
        total = await transaction_dal.count_transactions_by_user(user_id=user_id)
        limit = app_cfg.default_page_limit
        offset = 0

    return TransactionListResponse(
        transactions=[
            TransactionResponse(
                id=t.id,
                amount=t.amount,
                description=t.description,
                transaction_date=t.transaction_date,
                category_id=t.category_id,
                user_id=t.user_id,
            )
            for t in transactions
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


async def _get_transaction_by_id(
    transaction_id: UUID, user_id: UUID, session: AsyncSession
) -> TransactionResponse:
    """Get a transaction by ID."""
    transaction_dal = TransactionDAL(session=session)
    transaction = await transaction_dal.get_transaction_by_id(transaction_id, user_id)

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )

    return TransactionResponse(
        id=transaction.id,
        amount=transaction.amount,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        category_id=transaction.category_id,
        user_id=transaction.user_id,
    )


async def _update_transaction(
    transaction_id: UUID,
    body: TransactionUpdate,
    user_id: UUID,
    session: AsyncSession,
) -> TransactionResponse:
    """Update a transaction."""
    if body.category_id:
        category_dal = CategoryDAL(session=session)
        category = await category_dal.get_category_by_id(body.category_id, user_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
            )

    transaction_dal = TransactionDAL(session=session)
    transaction = await transaction_dal.update_transaction(
        transaction_id=transaction_id,
        user_id=user_id,
        amount=body.amount,
        description=body.description,
        category_id=body.category_id,
        transaction_date=body.transaction_date,
    )

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )

    return TransactionResponse(
        id=transaction.id,
        amount=transaction.amount,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        category_id=transaction.category_id,
        user_id=transaction.user_id,
    )


async def _delete_transaction(
    transaction_id: UUID, user_id: UUID, session: AsyncSession
) -> None:
    """Delete a transaction."""
    transaction_dal = TransactionDAL(session=session)
    deleted = await transaction_dal.delete_transaction(transaction_id, user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )


async def _get_transaction_summary(
    user_id: UUID,
    session: AsyncSession,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> TransactionSummaryResponse:
    """Get transaction summary (income, expense, balance)."""
    transaction_dal = TransactionDAL(session=session)
    summary = await transaction_dal.get_transaction_summary(
        user_id=user_id, start_date=start_date, end_date=end_date
    )

    return TransactionSummaryResponse(
        total_income=summary["total_income"],
        total_expense=summary["total_expense"],
        balance=summary["balance"],
        period_start=start_date,
        period_end=end_date,
    )
