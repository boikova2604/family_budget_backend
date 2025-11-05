"""Tests for Transaction DAL module."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from routers.transaction.dal import TransactionDAL
from routers.transaction.models import Transaction


class TestTransactionDAL:
    """Test cases for TransactionDAL class."""

    @pytest.mark.asyncio
    async def test_create_transaction_success(self, mock_session):
        """Test successful transaction creation."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        amount = Decimal("100.50")
        category_id = uuid4()
        user_id = uuid4()
        description = "Test transaction"

        # Act
        result = await transaction_dal.create_transaction(
            amount=amount,
            category_id=category_id,
            user_id=user_id,
            description=description,
        )

        # Assert
        assert isinstance(result, Transaction)
        assert result.amount == amount
        assert result.category_id == category_id
        assert result.user_id == user_id
        assert result.description == description
        mock_session.add.assert_called_once()
        mock_session.flush.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transaction_by_id_success(self, mock_session):
        """Test successful transaction retrieval by ID."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        transaction_id = uuid4()
        user_id = uuid4()
        sample_transaction = Transaction(
            id=transaction_id,
            amount=Decimal("50.00"),
            category_id=uuid4(),
            user_id=user_id,
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_transaction
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.get_transaction_by_id(transaction_id, user_id)

        # Assert
        assert result == sample_transaction
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transaction_by_id_not_found(self, mock_session):
        """Test transaction not found by ID."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        transaction_id = uuid4()
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.get_transaction_by_id(transaction_id, user_id)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_transactions_by_user(self, mock_session):
        """Test getting all transactions for a user."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        user_id = uuid4()

        sample_transactions = [
            Transaction(
                id=uuid4(),
                amount=Decimal("100.00"),
                category_id=uuid4(),
                user_id=user_id,
            ),
            Transaction(
                id=uuid4(),
                amount=Decimal("200.00"),
                category_id=uuid4(),
                user_id=user_id,
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = sample_transactions
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.get_transactions_by_user(user_id)

        # Assert
        assert len(result) == 2
        assert result == sample_transactions

    @pytest.mark.asyncio
    async def test_update_transaction_success(self, mock_session):
        """Test successful transaction update."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        transaction_id = uuid4()
        user_id = uuid4()
        updated_transaction = Transaction(
            id=transaction_id,
            amount=Decimal("150.00"),
            category_id=uuid4(),
            user_id=user_id,
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = updated_transaction
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.update_transaction(
            transaction_id=transaction_id,
            user_id=user_id,
            amount=Decimal("150.00"),
        )

        # Assert
        assert result == updated_transaction
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_transaction_success(self, mock_session):
        """Test successful transaction deletion."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        transaction_id = uuid4()
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.rowcount = 1
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.delete_transaction(transaction_id, user_id)

        # Assert
        assert result is True
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_count_transactions_by_user(self, mock_session):
        """Test counting transactions for a user."""
        # Arrange
        transaction_dal = TransactionDAL(session=mock_session)
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.scalar_one.return_value = 5
        mock_session.execute.return_value = mock_result

        # Act
        result = await transaction_dal.count_transactions_by_user(user_id)

        # Assert
        assert result == 5

