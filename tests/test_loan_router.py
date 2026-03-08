"""Tests for Loan router endpoints."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.loan.schemas import LoanListResponse, LoanResponse


class TestLoanRouter:
    """Test cases for Loan router endpoints."""

    @pytest.fixture
    def mock_user_id(self):
        return str(uuid4())

    @pytest.fixture
    def mock_loan_response(self):
        return LoanResponse(
            id=uuid4(),
            name="Mortgage",
            total_amount=Decimal("3000000.00"),
            remaining_amount=Decimal("2450000.00"),
            monthly_payment=Decimal("32500.00"),
            interest_rate=Decimal("12.50"),
            start_date=date(2023, 1, 15),
            end_date=None,
            user_id=uuid4(),
        )

    @pytest.mark.asyncio
    async def test_list_loans_endpoint(self, client, mock_user_id):
        """Test GET /api/loan/ endpoint."""
        mock_response = LoanListResponse(loans=[], total=0)

        with patch(
            "routers.loan.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.loan.router._get_loans",
                new_callable=AsyncMock,
                return_value=mock_response,
            ) as mock_get:
                response = client.get(
                    "/api/loan/",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert response.json()["total"] == 0
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_loan_endpoint(
        self, client, mock_user_id, mock_loan_response
    ):
        """Test POST /api/loan/ endpoint."""
        with patch(
            "routers.loan.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.loan.router._create_loan",
                new_callable=AsyncMock,
                return_value=mock_loan_response,
            ) as mock_create:
                response = client.post(
                    "/api/loan/",
                    json={
                        "name": "Mortgage",
                        "total_amount": "3000000",
                        "remaining_amount": "2450000",
                        "monthly_payment": "32500",
                        "interest_rate": "12.5",
                        "start_date": "2023-01-15",
                    },
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_201_CREATED
                assert response.json()["name"] == "Mortgage"
                mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_loan_endpoint(self, client, mock_user_id):
        """Test DELETE /api/loan/{loan_id} endpoint."""
        loan_id = uuid4()

        with patch(
            "routers.loan.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.loan.router._delete_loan",
                new_callable=AsyncMock,
                return_value=None,
            ) as mock_delete:
                response = client.delete(
                    f"/api/loan/{loan_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_204_NO_CONTENT
                mock_delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_loans_unauthorized_without_cookie(self, client):
        """Test GET /api/loan/ without auth cookie returns 401."""
        response = client.get("/api/loan/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
