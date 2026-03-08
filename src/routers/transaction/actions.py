"""Business logic actions for Transaction operations."""

from datetime import datetime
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
    """Create a new transaction.

    Args:
        body: Transaction creation data
        user_id: ID of the user creating the transaction
        session: Database session

    Returns:
        Created transaction response

    Raises:
        HTTPException: If user or category not found
    """
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Parse and convert amount
    try:
        if isinstance(body.amount, str):
            amount = Decimal(body.amount)
        elif isinstance(body.amount, (int, float)):
            amount = Decimal(str(body.amount))
        else:
            amount = body.amount
        
        if amount <= 0:
            raise ValueError("Amount must be positive")
    except (ValueError, TypeError) as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid amount: {str(e)}"
        )

    # Resolve category_id: if it's a string, treat as name; if UUID-like, treat as ID
    category_dal = CategoryDAL(session=session)
    category_id: UUID
    
    if isinstance(body.category_id, UUID):
        category_id = body.category_id
    else:
        # Try to find category by name
        category = await category_dal.get_category_by_name(
            name=str(body.category_id), user_id=user_id
        )
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category '{body.category_id}' not found",
            )
        category_id = category.id

    # Verify category exists and belongs to user
    category = await category_dal.get_category_by_id(category_id, user_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    transaction_dal = TransactionDAL(session=session)
    transaction = await transaction_dal.create_transaction(
        amount=amount,
        category_id=category_id,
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
    """Get transactions for the user with optional filters.

    Args:
        user_id: User ID
        session: Database session
        filters: Optional filters for transactions

    Returns:
        List of transactions with pagination info
    """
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
    """Get a transaction by ID.

    Args:
        transaction_id: Transaction ID
        user_id: User ID to verify ownership
        session: Database session

    Returns:
        Transaction response

    Raises:
        HTTPException: If transaction not found
    """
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
    """Update a transaction.

    Args:
        transaction_id: Transaction ID
        body: Transaction update data
        user_id: User ID to verify ownership
        session: Database session

    Returns:
        Updated transaction response

    Raises:
        HTTPException: If transaction or category not found
    """
    # Parse and convert amount if provided
    amount: Decimal | None = None
    if body.amount is not None:
        try:
            if isinstance(body.amount, str):
                amount = Decimal(body.amount)
            elif isinstance(body.amount, (int, float)):
                amount = Decimal(str(body.amount))
            else:
                amount = body.amount
            
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except (ValueError, TypeError) as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid amount: {str(e)}"
            )

    # Resolve category_id if provided: if it's a string, treat as name; if UUID-like, treat as ID
    category_id: UUID | None = None
    if body.category_id:
        category_dal = CategoryDAL(session=session)
        if isinstance(body.category_id, UUID):
            category_id = body.category_id
        else:
            # Try to find category by name
            category = await category_dal.get_category_by_name(
                name=str(body.category_id), user_id=user_id
            )
            if not category:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Category '{body.category_id}' not found",
                )
            category_id = category.id

        # Verify category exists and belongs to user
        category = await category_dal.get_category_by_id(category_id, user_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
            )

    transaction_dal = TransactionDAL(session=session)
    transaction = await transaction_dal.update_transaction(
        transaction_id=transaction_id,
        user_id=user_id,
        amount=amount,
        description=body.description,
        category_id=category_id,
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
    """Delete a transaction.

    Args:
        transaction_id: Transaction ID
        user_id: User ID to verify ownership
        session: Database session

    Raises:
        HTTPException: If transaction not found
    """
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
    """Get transaction summary (income, expense, balance).

    Args:
        user_id: User ID
        session: Database session
        start_date: Optional start date filter
        end_date: Optional end date filter

    Returns:
        Transaction summary response
    """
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
