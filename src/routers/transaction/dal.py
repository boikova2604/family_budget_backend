"""Data Access Layer for Transaction entity."""

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import and_, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from routers.transaction.models import Transaction


class TransactionDAL:
    """Data Access Layer for Transaction entity."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_transaction(
        self,
        *,
        amount: Decimal,
        category_id: UUID,
        user_id: UUID,
        description: str | None = None,
        transaction_date: datetime | None = None,
    ) -> Transaction:
        """Create a new transaction.

        Args:
            amount: Transaction amount (must be positive)
            category_id: Category ID
            user_id: User ID who owns the transaction
            description: Optional transaction description
            transaction_date: Optional transaction date (defaults to now)

        Returns:
            The newly created Transaction instance
        """
        transaction = Transaction(
            amount=amount,
            category_id=category_id,
            user_id=user_id,
            description=description,
            transaction_date=transaction_date or datetime.now(UTC),
        )
        self.session.add(transaction)
        await self.session.flush()
        return transaction

    async def get_transaction_by_id(
        self, transaction_id: UUID, user_id: UUID
    ) -> Transaction | None:
        """Get transaction by ID, ensuring it belongs to the user.

        Args:
            transaction_id: Transaction ID
            user_id: User ID to verify ownership

        Returns:
            Transaction if found and belongs to user, None otherwise
        """
        result = await self.session.execute(
            select(Transaction).where(
                Transaction.id == transaction_id, Transaction.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_transactions_by_user(
        self,
        user_id: UUID,
        *,
        category_id: UUID | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Transaction]:
        """Get transactions for a user with optional filters.

        Args:
            user_id: User ID
            category_id: Optional category filter
            start_date: Optional start date filter
            end_date: Optional end date filter
            min_amount: Optional minimum amount filter
            max_amount: Optional maximum amount filter
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of transactions
        """
        query = select(Transaction).where(Transaction.user_id == user_id)

        if category_id:
            query = query.where(Transaction.category_id == category_id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        if min_amount is not None:
            query = query.where(Transaction.amount >= min_amount)
        if max_amount is not None:
            query = query.where(Transaction.amount <= max_amount)

        query = query.order_by(Transaction.transaction_date.desc()).limit(limit).offset(
            offset
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_transaction(
        self,
        *,
        transaction_id: UUID,
        user_id: UUID,
        amount: Decimal | None = None,
        description: str | None = None,
        category_id: UUID | None = None,
        transaction_date: datetime | None = None,
    ) -> Transaction | None:
        """Update a transaction.

        Args:
            transaction_id: Transaction ID
            user_id: User ID to verify ownership
            amount: Optional new amount
            description: Optional new description
            category_id: Optional new category ID
            transaction_date: Optional new transaction date

        Returns:
            Updated Transaction if found, None otherwise
        """
        update_values = {}
        if amount is not None:
            update_values["amount"] = amount
        if description is not None:
            update_values["description"] = description
        if category_id is not None:
            update_values["category_id"] = category_id
        if transaction_date is not None:
            update_values["transaction_date"] = transaction_date

        if not update_values:
            # No changes to apply
            return await self.get_transaction_by_id(transaction_id, user_id)

        result = await self.session.execute(
            update(Transaction)
            .where(
                Transaction.id == transaction_id, Transaction.user_id == user_id
            )
            .values(**update_values)
            .returning(Transaction)
        )
        return result.scalar_one_or_none()

    async def delete_transaction(self, transaction_id: UUID, user_id: UUID) -> bool:
        """Delete a transaction.

        Args:
            transaction_id: Transaction ID
            user_id: User ID to verify ownership

        Returns:
            True if transaction was deleted, False if not found
        """
        result = await self.session.execute(
            delete(Transaction).where(
                Transaction.id == transaction_id, Transaction.user_id == user_id
            )
        )
        return result.rowcount > 0

    async def count_transactions_by_user(
        self,
        user_id: UUID,
        *,
        category_id: UUID | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> int:
        """Count transactions for a user with optional filters.

        Args:
            user_id: User ID
            category_id: Optional category filter
            start_date: Optional start date filter
            end_date: Optional end date filter

        Returns:
            Number of transactions
        """
        query = select(func.count(Transaction.id)).where(Transaction.user_id == user_id)

        if category_id:
            query = query.where(Transaction.category_id == category_id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)

        result = await self.session.execute(query)
        return result.scalar_one() or 0

    async def get_transaction_summary(
        self,
        user_id: UUID,
        *,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> dict[str, Decimal]:
        """Get transaction summary (total income and expense).

        Args:
            user_id: User ID
            start_date: Optional start date filter
            end_date: Optional end date filter

        Returns:
            Dictionary with 'total_income' and 'total_expense'
        """
        from routers.category.enums import CategoryType
        from routers.category.models import Category

        # Build conditions
        conditions = [Transaction.user_id == user_id]
        if start_date:
            conditions.append(Transaction.transaction_date >= start_date)
        if end_date:
            conditions.append(Transaction.transaction_date <= end_date)

        # Get income transactions
        income_query = (
            select(func.coalesce(func.sum(Transaction.amount), 0))
            .join(Category, Transaction.category_id == Category.id)
            .where(
                and_(
                    *conditions,
                    Category.category_type == CategoryType.INCOME,
                )
            )
        )
        income_result = await self.session.execute(income_query)
        total_income = income_result.scalar_one() or Decimal("0")

        # Get expense transactions
        expense_query = (
            select(func.coalesce(func.sum(Transaction.amount), 0))
            .join(Category, Transaction.category_id == Category.id)
            .where(
                and_(
                    *conditions,
                    Category.category_type == CategoryType.EXPENSE,
                )
            )
        )
        expense_result = await self.session.execute(expense_query)
        total_expense = expense_result.scalar_one() or Decimal("0")

        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": total_income - total_expense,
        }
