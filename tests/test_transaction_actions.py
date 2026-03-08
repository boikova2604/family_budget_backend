"""Tests for Transaction actions module."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import HTTPException, status

from routers.category.enums import CategoryType
from routers.category.models import Category
from routers.transaction.actions import (
    _create_transaction,
    _delete_transaction,
    _get_transaction_by_id,
    _get_transaction_summary,
    _get_transactions,
    _update_transaction,
)
from routers.transaction.models import Transaction
from routers.transaction.schemas import (
    TransactionCreate,
    TransactionFilter,
    TransactionUpdate,
)


class TestTransactionActions:
    """Test cases for Transaction actions."""

    @pytest.mark.asyncio
    async def test_create_transaction_success(self, mock_session):
        """Test successful transaction creation."""
        # Arrange
        user_id = uuid4()
        category_id = uuid4()
        body = TransactionCreate(
            amount=Decimal("100.50"),
            category_id=str(category_id),
            description="Test transaction",
        )

        mock_user = MagicMock()
        mock_user.id = user_id

        mock_category = Category(
            id=category_id,
            name="Food",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

        created_transaction = Transaction(
            id=uuid4(),
            amount=body.amount,
            category_id=category_id,
            user_id=user_id,
            description=body.description,
            transaction_date=datetime.now(UTC),
        )

        with patch("routers.transaction.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=mock_user)
            mock_user_dal_class.return_value = mock_user_dal

            with patch(
                "routers.transaction.actions.CategoryDAL"
            ) as mock_category_dal_class:
                mock_category_dal = AsyncMock()
                mock_category_dal.get_category_by_id = AsyncMock(
                    return_value=mock_category
                )
                mock_category_dal_class.return_value = mock_category_dal

                with patch(
                    "routers.transaction.actions.TransactionDAL"
                ) as mock_transaction_dal_class:
                    mock_transaction_dal = AsyncMock()
                    mock_transaction_dal.create_transaction = AsyncMock(
                        return_value=created_transaction
                    )
                    mock_transaction_dal_class.return_value = mock_transaction_dal

                    # Act
                    result = await _create_transaction(body, user_id, mock_session)

                    # Assert
                    assert result.amount == body.amount
                    assert result.category_id == category_id
                    mock_transaction_dal.create_transaction.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_transaction_by_category_name(self, mock_session):
        """Test transaction creation with category name instead of UUID."""
        user_id = uuid4()
        category_id = uuid4()
        body = TransactionCreate(
            amount=Decimal("100.50"),
            category_id="Зарплата",
            description="Salary",
        )

        mock_user = MagicMock()
        mock_user.id = user_id

        mock_category = Category(
            id=category_id,
            name="Зарплата",
            category_type=CategoryType.INCOME,
            user_id=user_id,
        )

        created_transaction = Transaction(
            id=uuid4(),
            amount=body.amount,
            category_id=category_id,
            user_id=user_id,
            description=body.description,
            transaction_date=datetime.now(UTC),
        )

        with patch("routers.transaction.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=mock_user)
            mock_user_dal_class.return_value = mock_user_dal

            with patch(
                "routers.transaction.actions.CategoryDAL"
            ) as mock_category_dal_class:
                mock_category_dal = AsyncMock()
                mock_category_dal.get_category_by_id = AsyncMock()
                mock_category_dal.get_category_by_name = AsyncMock(
                    return_value=mock_category
                )
                mock_category_dal_class.return_value = mock_category_dal

                with patch(
                    "routers.transaction.actions.TransactionDAL"
                ) as mock_transaction_dal_class:
                    mock_transaction_dal = AsyncMock()
                    mock_transaction_dal.create_transaction = AsyncMock(
                        return_value=created_transaction
                    )
                    mock_transaction_dal_class.return_value = mock_transaction_dal

                    result = await _create_transaction(
                        body, user_id, mock_session
                    )

                    assert result.category_id == category_id
                    mock_category_dal.get_category_by_name.assert_called_once_with(
                        name="Зарплата", user_id=user_id
                    )

    @pytest.mark.asyncio
    async def test_create_transaction_user_not_found(self, mock_session):
        """Test transaction creation when user not found."""
        # Arrange
        user_id = uuid4()
        body = TransactionCreate(
            amount=Decimal("100.50"), category_id=str(uuid4())
        )

        with patch("routers.transaction.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=None)
            mock_user_dal_class.return_value = mock_user_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _create_transaction(body, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_create_transaction_category_not_found(self, mock_session):
        """Test transaction creation when category not found."""
        # Arrange
        user_id = uuid4()
        category_id = uuid4()
        body = TransactionCreate(
            amount=Decimal("100.50"), category_id=str(category_id)
        )

        mock_user = MagicMock()
        mock_user.id = user_id

        with patch("routers.transaction.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=mock_user)
            mock_user_dal_class.return_value = mock_user_dal

            with patch(
                "routers.transaction.actions.CategoryDAL"
            ) as mock_category_dal_class:
                mock_category_dal = AsyncMock()
                mock_category_dal.get_category_by_id = AsyncMock(return_value=None)
                mock_category_dal.get_category_by_name = AsyncMock(return_value=None)
                mock_category_dal.count_categories_by_user = AsyncMock(
                    return_value=1
                )
                mock_category_dal.create_category = AsyncMock()
                mock_category_dal_class.return_value = mock_category_dal

                # Act & Assert
                with pytest.raises(HTTPException) as exc_info:
                    await _create_transaction(body, user_id, mock_session)

                assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
                assert "not found" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_get_transactions_success(self, mock_session):
        """Test successful retrieval of transactions."""
        # Arrange
        user_id = uuid4()
        transactions = [
            Transaction(
                id=uuid4(),
                amount=Decimal("100.00"),
                category_id=uuid4(),
                user_id=user_id,
                transaction_date=datetime.now(UTC),
            ),
            Transaction(
                id=uuid4(),
                amount=Decimal("200.00"),
                category_id=uuid4(),
                user_id=user_id,
                transaction_date=datetime.now(UTC),
            ),
        ]

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.get_transactions_by_user = AsyncMock(
                return_value=transactions
            )
            mock_transaction_dal.count_transactions_by_user = AsyncMock(return_value=2)
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act
            result = await _get_transactions(user_id, mock_session, None)

            # Assert
            assert result.total == 2
            assert len(result.transactions) == 2
            assert result.transactions[0].amount == Decimal("100.00")

    @pytest.mark.asyncio
    async def test_get_transactions_with_filters(self, mock_session):
        """Test transaction retrieval with filters."""
        # Arrange
        user_id = uuid4()
        category_id = uuid4()
        filters = TransactionFilter(category_id=category_id, limit=50, offset=0)

        transactions = [
            Transaction(
                id=uuid4(),
                amount=Decimal("100.00"),
                category_id=category_id,
                user_id=user_id,
                transaction_date=datetime.now(UTC),
            )
        ]

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.get_transactions_by_user = AsyncMock(
                return_value=transactions
            )
            mock_transaction_dal.count_transactions_by_user = AsyncMock(return_value=1)
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act
            result = await _get_transactions(user_id, mock_session, filters)

            # Assert
            assert result.total == 1
            assert result.limit == 50
            assert result.offset == 0

    @pytest.mark.asyncio
    async def test_get_transaction_by_id_success(self, mock_session):
        """Test successful retrieval of transaction by ID."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()
        transaction = Transaction(
            id=transaction_id,
            amount=Decimal("100.00"),
            category_id=uuid4(),
            user_id=user_id,
            transaction_date=datetime.now(UTC),
        )

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.get_transaction_by_id = AsyncMock(
                return_value=transaction
            )
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act
            result = await _get_transaction_by_id(transaction_id, user_id, mock_session)

            # Assert
            assert result.id == transaction_id
            assert result.amount == Decimal("100.00")

    @pytest.mark.asyncio
    async def test_get_transaction_by_id_not_found(self, mock_session):
        """Test transaction retrieval when not found."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.get_transaction_by_id = AsyncMock(return_value=None)
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _get_transaction_by_id(transaction_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_update_transaction_success(self, mock_session):
        """Test successful transaction update."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()
        new_category_id = uuid4()
        body = TransactionUpdate(
            amount=Decimal("150.00"), category_id=str(new_category_id)
        )

        mock_category = Category(
            id=new_category_id,
            name="Food",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

        updated_transaction = Transaction(
            id=transaction_id,
            amount=Decimal("150.00"),
            category_id=new_category_id,
            user_id=user_id,
            transaction_date=datetime.now(UTC),
        )

        with patch(
            "routers.transaction.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.get_category_by_id = AsyncMock(
                return_value=mock_category
            )
            mock_category_dal.get_category_by_name = AsyncMock()
            mock_category_dal.count_categories_by_user = AsyncMock()
            mock_category_dal_class.return_value = mock_category_dal

            with patch(
                "routers.transaction.actions.TransactionDAL"
            ) as mock_transaction_dal_class:
                mock_transaction_dal = AsyncMock()
                mock_transaction_dal.update_transaction = AsyncMock(
                    return_value=updated_transaction
                )
                mock_transaction_dal_class.return_value = mock_transaction_dal

                # Act
                result = await _update_transaction(
                    transaction_id, body, user_id, mock_session
                )

                # Assert
                assert result.amount == Decimal("150.00")
                assert result.category_id == new_category_id
                mock_transaction_dal.update_transaction.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_transaction_category_not_found(self, mock_session):
        """Test transaction update when category not found."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()
        body = TransactionUpdate(category_id=str(uuid4()))

        with patch(
            "routers.transaction.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.get_category_by_id = AsyncMock(return_value=None)
            mock_category_dal.get_category_by_name = AsyncMock(return_value=None)
            mock_category_dal.count_categories_by_user = AsyncMock(
                return_value=1
            )
            mock_category_dal.create_category = AsyncMock()
            mock_category_dal_class.return_value = mock_category_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _update_transaction(
                    transaction_id, body, user_id, mock_session
                )

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "not found" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_delete_transaction_success(self, mock_session):
        """Test successful transaction deletion."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.delete_transaction = AsyncMock(return_value=True)
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act
            await _delete_transaction(transaction_id, user_id, mock_session)

            # Assert
            mock_transaction_dal.delete_transaction.assert_called_once_with(
                transaction_id, user_id
            )

    @pytest.mark.asyncio
    async def test_delete_transaction_not_found(self, mock_session):
        """Test transaction deletion when not found."""
        # Arrange
        transaction_id = uuid4()
        user_id = uuid4()

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.delete_transaction = AsyncMock(return_value=False)
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _delete_transaction(transaction_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_get_transaction_summary_success(self, mock_session):
        """Test successful transaction summary retrieval."""
        # Arrange
        user_id = uuid4()
        summary = {
            "total_income": Decimal("1000.00"),
            "total_expense": Decimal("500.00"),
            "balance": Decimal("500.00"),
        }

        with patch(
            "routers.transaction.actions.TransactionDAL"
        ) as mock_transaction_dal_class:
            mock_transaction_dal = AsyncMock()
            mock_transaction_dal.get_transaction_summary = AsyncMock(
                return_value=summary
            )
            mock_transaction_dal_class.return_value = mock_transaction_dal

            # Act
            result = await _get_transaction_summary(user_id, mock_session)

            # Assert
            assert result.total_income == Decimal("1000.00")
            assert result.total_expense == Decimal("500.00")
            assert result.balance == Decimal("500.00")
