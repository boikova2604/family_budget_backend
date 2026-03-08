"""Tests for Deposit router endpoints."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.deposit.schemas import DepositListResponse, DepositResponse


class TestDepositRouter:
    """Test cases for Deposit router endpoints."""

    @pytest.fixture
    def mock_user_id(self):
        return str(uuid4())

    @pytest.fixture
    def mock_deposit_response(self):
        return DepositResponse(
            id=uuid4(),
            name="Savings",
            amount=Decimal("500000.00"),
            interest_rate=Decimal("10.00"),
            start_date=date(2025, 3, 1),
            end_date=date(2026, 3, 1),
            user_id=uuid4(),
        )

    @pytest.mark.asyncio
    async def test_list_deposits_endpoint(self, client, mock_user_id):
        """Test GET /api/deposit/ endpoint."""
        mock_response = DepositListResponse(deposits=[], total=0)

        with patch(
            "routers.deposit.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.deposit.router._get_deposits",
                new_callable=AsyncMock,
                return_value=mock_response,
            ) as mock_get:
                response = client.get(
                    "/api/deposit/",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert response.json()["total"] == 0
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_deposit_endpoint(
        self, client, mock_user_id, mock_deposit_response
    ):
        """Test POST /api/deposit/ endpoint."""
        with patch(
            "routers.deposit.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.deposit.router._create_deposit",
                new_callable=AsyncMock,
                return_value=mock_deposit_response,
            ) as mock_create:
                response = client.post(
                    "/api/deposit/",
                    json={
                        "name": "Savings",
                        "amount": "500000",
                        "interest_rate": "10.0",
                        "start_date": "2025-03-01",
                        "end_date": "2026-03-01",
                    },
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_201_CREATED
                assert response.json()["name"] == "Savings"
                mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_deposit_endpoint(self, client, mock_user_id):
        """Test DELETE /api/deposit/{deposit_id} endpoint."""
        deposit_id = uuid4()

        with patch(
            "routers.deposit.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.deposit.router._delete_deposit",
                new_callable=AsyncMock,
                return_value=None,
            ) as mock_delete:
                response = client.delete(
                    f"/api/deposit/{deposit_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_204_NO_CONTENT
                mock_delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_deposits_unauthorized_without_cookie(self, client):
        """Test GET /api/deposit/ without auth cookie returns 401."""
        response = client.get("/api/deposit/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
