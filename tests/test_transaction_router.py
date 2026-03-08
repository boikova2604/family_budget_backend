"""Tests for Transaction router endpoints."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.transaction.schemas import TransactionResponse, TransactionSummaryResponse


class TestTransactionRouter:
    """Test cases for Transaction router endpoints (use app, client from conftest)."""

    @pytest.fixture
    def mock_user_id(self):
        """Mock user ID."""
        return str(uuid4())

    @pytest.fixture
    def mock_transaction_response(self):
        """Mock transaction response."""
        transaction_id = uuid4()
        category_id = uuid4()
        user_id = uuid4()
        return TransactionResponse(
            id=transaction_id,
            amount=Decimal("100.50"),
            description="Test transaction",
            transaction_date=datetime.now(UTC),
            category_id=category_id,
            user_id=user_id,
        )

    @pytest.mark.asyncio
    async def test_create_transaction_endpoint(
        self, client, mock_user_id, mock_transaction_response
    ):
        """Test POST /api/transaction/ endpoint."""
        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._create_transaction",
                new_callable=AsyncMock,
                return_value=mock_transaction_response,
            ) as mock_create:
                response = client.post(
                    "/api/transaction/",
                    json={
                        "amount": "100.50",
                        "category_id": str(uuid4()),
                        "description": "Test transaction",
                    },
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_201_CREATED
                assert Decimal(response.json()["amount"]) == Decimal("100.50")
                mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_transactions_endpoint(self, client, mock_user_id):
        """Test GET /api/transaction/ endpoint."""
        from routers.transaction.schemas import TransactionListResponse

        mock_response = TransactionListResponse(
            transactions=[], total=0, limit=100, offset=0
        )

        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._get_transactions",
                new_callable=AsyncMock,
                return_value=mock_response,
            ) as mock_get:
                response = client.get(
                    "/api/transaction/",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transaction_summary_endpoint(self, client, mock_user_id):
        """Test GET /api/transaction/summary endpoint."""
        mock_response = TransactionSummaryResponse(
            total_income=Decimal("1000.00"),
            total_expense=Decimal("500.00"),
            balance=Decimal("500.00"),
            period_start=None,
            period_end=None,
        )

        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._get_transaction_summary",
                new_callable=AsyncMock,
                return_value=mock_response,
            ) as mock_summary:
                response = client.get(
                    "/api/transaction/summary",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert Decimal(response.json()["total_income"]) == Decimal("1000.00")
                mock_summary.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transaction_by_id_endpoint(
        self, client, mock_user_id, mock_transaction_response
    ):
        """Test GET /api/transaction/{transaction_id} endpoint."""
        transaction_id = uuid4()

        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._get_transaction_by_id",
                new_callable=AsyncMock,
                return_value=mock_transaction_response,
            ) as mock_get:
                response = client.get(
                    f"/api/transaction/{transaction_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert Decimal(response.json()["amount"]) == Decimal("100.50")
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_transaction_endpoint(self, client, mock_user_id):
        """Test PUT /api/transaction/{transaction_id} endpoint."""
        transaction_id = uuid4()
        updated_response = TransactionResponse(
            id=transaction_id,
            amount=Decimal("150.00"),
            description="Updated transaction",
            transaction_date=datetime.now(UTC),
            category_id=uuid4(),
            user_id=uuid4(),
        )

        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._update_transaction",
                new_callable=AsyncMock,
                return_value=updated_response,
            ) as mock_update:
                response = client.put(
                    f"/api/transaction/{transaction_id}",
                    json={"amount": "150.00"},
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert Decimal(response.json()["amount"]) == Decimal("150.00")
                mock_update.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_transaction_endpoint(self, client, mock_user_id):
        """Test DELETE /api/transaction/{transaction_id} endpoint."""
        transaction_id = uuid4()

        with patch(
            "routers.transaction.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.transaction.router._delete_transaction",
                new_callable=AsyncMock,
                return_value=None,
            ) as mock_delete:
                response = client.delete(
                    f"/api/transaction/{transaction_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_204_NO_CONTENT
                mock_delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_transactions_unauthorized_without_cookie(self, client):
        """Test GET /api/transaction/ without auth cookie returns 401."""
        response = client.get("/api/transaction/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_create_transaction_unauthorized_without_cookie(self, client):
        """Test POST /api/transaction/ without auth cookie returns 401."""
        response = client.post(
            "/api/transaction/",
            json={
                "amount": "100.50",
                "category_id": str(uuid4()),
                "description": "Test",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
