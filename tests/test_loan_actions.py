"""Tests for Loan actions module."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import HTTPException, status

from routers.loan.actions import _create_loan, _delete_loan, _get_loans
from routers.loan.models import Loan
from routers.loan.schemas import LoanCreate


class TestLoanActions:
    """Test cases for Loan actions."""

    @pytest.mark.asyncio
    async def test_create_loan_success(self, mock_session):
        """Test successful loan creation."""
        user_id = uuid4()
        body = LoanCreate(
            name="Mortgage",
            total_amount=Decimal("3000000"),
            remaining_amount=Decimal("2450000"),
            monthly_payment=Decimal("32500"),
            interest_rate=Decimal("12.5"),
            start_date=date(2023, 1, 15),
            end_date=date(2043, 1, 15),
        )

        created_loan = Loan(
            id=uuid4(),
            name=body.name,
            total_amount=body.total_amount,
            remaining_amount=body.remaining_amount,
            monthly_payment=body.monthly_payment,
            interest_rate=body.interest_rate,
            start_date=body.start_date,
            end_date=body.end_date,
            user_id=user_id,
        )

        with patch("routers.loan.actions.LoanDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.create_loan = AsyncMock(return_value=created_loan)
            mock_dal_class.return_value = mock_dal

            result = await _create_loan(body, user_id, mock_session)

            assert result.id == created_loan.id
            assert result.name == body.name
            assert result.total_amount == body.total_amount
            mock_dal.create_loan.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_loans_success(self, mock_session):
        """Test successful retrieval of loans."""
        user_id = uuid4()
        loans = [
            Loan(
                id=uuid4(),
                name="Mortgage",
                total_amount=Decimal("3000000"),
                remaining_amount=Decimal("2450000"),
                monthly_payment=Decimal("32500"),
                interest_rate=Decimal("12.5"),
                start_date=date(2023, 1, 15),
                end_date=None,
                user_id=user_id,
            ),
        ]

        with patch("routers.loan.actions.LoanDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.get_loans_by_user = AsyncMock(return_value=loans)
            mock_dal.count_loans_by_user = AsyncMock(return_value=1)
            mock_dal_class.return_value = mock_dal

            result = await _get_loans(user_id, mock_session)

            assert result.total == 1
            assert len(result.loans) == 1
            assert result.loans[0].name == "Mortgage"

    @pytest.mark.asyncio
    async def test_delete_loan_success(self, mock_session):
        """Test successful loan deletion."""
        loan_id = uuid4()
        user_id = uuid4()

        with patch("routers.loan.actions.LoanDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.delete_loan = AsyncMock(return_value=True)
            mock_dal_class.return_value = mock_dal

            await _delete_loan(loan_id, user_id, mock_session)

            mock_dal.delete_loan.assert_called_once_with(loan_id, user_id)

    @pytest.mark.asyncio
    async def test_delete_loan_not_found(self, mock_session):
        """Test loan deletion when not found."""
        loan_id = uuid4()
        user_id = uuid4()

        with patch("routers.loan.actions.LoanDAL") as mock_dal_class:
            mock_dal = AsyncMock()
            mock_dal.delete_loan = AsyncMock(return_value=False)
            mock_dal_class.return_value = mock_dal

            with pytest.raises(HTTPException) as exc_info:
                await _delete_loan(loan_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "Loan not found" in exc_info.value.detail
