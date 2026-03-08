"""Tests for Deposit actions module."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import HTTPException, status

from routers.deposit.actions import _create_deposit, _delete_deposit, _get_deposits
from routers.deposit.models import Deposit
from routers.deposit.schemas import DepositCreate


class TestDepositActions:
    """Test cases for Deposit actions."""

    @pytest.mark.asyncio
    async def test_create_deposit_success(self, mock_session):
        """Test successful deposit creation."""
        user_id = uuid4()
        body = DepositCreate(
            name="Savings",
            amount=Decimal("500000"),
            interest_rate=Decimal("10.0"),
            start_date=date(2025, 3, 1),
            end_date=date(2026, 3, 1),
        )

        created_deposit = Deposit(
            id=uuid4(),
            name=body.name,
            amount=body.amount,
            interest_rate=body.interest_rate,
            start_date=body.start_date,
            end_date=body.end_date,
            user_id=user_id,
        )

        with patch("routers.deposit.actions.DepositDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.create_deposit = AsyncMock(return_value=created_deposit)
            mock_dal_class.return_value = mock_dal

            result = await _create_deposit(body, user_id, mock_session)

            assert result.id == created_deposit.id
            assert result.name == body.name
            assert result.amount == body.amount
            mock_dal.create_deposit.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_deposits_success(self, mock_session):
        """Test successful retrieval of deposits."""
        user_id = uuid4()
        deposits = [
            Deposit(
                id=uuid4(),
                name="Savings",
                amount=Decimal("500000"),
                interest_rate=Decimal("10.0"),
                start_date=date(2025, 3, 1),
                end_date=None,
                user_id=user_id,
            ),
        ]

        with patch("routers.deposit.actions.DepositDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.get_deposits_by_user = AsyncMock(return_value=deposits)
            mock_dal.count_deposits_by_user = AsyncMock(return_value=1)
            mock_dal_class.return_value = mock_dal

            result = await _get_deposits(user_id, mock_session)

            assert result.total == 1
            assert len(result.deposits) == 1
            assert result.deposits[0].name == "Savings"

    @pytest.mark.asyncio
    async def test_delete_deposit_success(self, mock_session):
        """Test successful deposit deletion."""
        deposit_id = uuid4()
        user_id = uuid4()

        with patch("routers.deposit.actions.DepositDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.delete_deposit = AsyncMock(return_value=True)
            mock_dal_class.return_value = mock_dal

            await _delete_deposit(deposit_id, user_id, mock_session)

            mock_dal.delete_deposit.assert_called_once_with(
                deposit_id, user_id
            )

    @pytest.mark.asyncio
    async def test_delete_deposit_not_found(self, mock_session):
        """Test deposit deletion when not found."""
        deposit_id = uuid4()
        user_id = uuid4()

        with patch("routers.deposit.actions.DepositDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.delete_deposit = AsyncMock(return_value=False)
            mock_dal_class.return_value = mock_dal

            with pytest.raises(HTTPException) as exc_info:
                await _delete_deposit(deposit_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "Deposit not found" in exc_info.value.detail
