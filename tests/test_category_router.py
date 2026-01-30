"""Tests for Category router endpoints."""

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.category.enums import CategoryType
from routers.category.schemas import CategoryCreate, CategoryResponse


class TestCategoryRouter:
    """Test cases for Category router endpoints (use app, client from conftest)."""

    @pytest.fixture
    def mock_user_id(self):
        """Mock user ID."""
        return str(uuid4())

    @pytest.fixture
    def mock_category_response(self):
        """Mock category response."""
        category_id = uuid4()
        user_id = uuid4()
        return CategoryResponse(
            id=category_id,
            name="Food",
            description="Food expenses",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

    @pytest.mark.asyncio
    async def test_create_category_endpoint(self, client, mock_user_id, mock_category_response):
        """Test POST /api/category/ endpoint."""
        with patch("routers.category.routers.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user_id

            with patch("routers.category.routers._create_category") as mock_create:
                mock_create.return_value = mock_category_response

                response = client.post(
                    "/api/category/",
                    json={
                        "name": "Food",
                        "category_type": "expense",
                        "description": "Food expenses",
                    },
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_201_CREATED
                assert response.json()["name"] == "Food"
                mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_categories_endpoint(self, client, mock_user_id):
        """Test GET /api/category/ endpoint."""
        from routers.category.schemas import CategoryListResponse

        mock_response = CategoryListResponse(categories=[], total=0)

        with patch("routers.category.routers.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user_id

            with patch("routers.category.routers._get_categories") as mock_get:
                mock_get.return_value = mock_response

                response = client.get(
                    "/api/category/",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_category_by_id_endpoint(self, client, mock_user_id, mock_category_response):
        """Test GET /api/category/{category_id} endpoint."""
        category_id = uuid4()

        with patch("routers.category.routers.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user_id

            with patch("routers.category.routers._get_category_by_id") as mock_get:
                mock_get.return_value = mock_category_response

                response = client.get(
                    f"/api/category/{category_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert response.json()["name"] == "Food"
                mock_get.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_category_endpoint(self, client, mock_user_id, mock_category_response):
        """Test PUT /api/category/{category_id} endpoint."""
        category_id = uuid4()

        with patch("routers.category.routers.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user_id

            with patch("routers.category.routers._update_category") as mock_update:
                updated_category = CategoryResponse(
                    id=category_id,
                    name="Updated Food",
                    description="Updated description",
                    category_type=CategoryType.EXPENSE,
                    user_id=uuid4(),
                )
                mock_update.return_value = updated_category

                response = client.put(
                    f"/api/category/{category_id}",
                    json={"name": "Updated Food"},
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                assert response.json()["name"] == "Updated Food"
                mock_update.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_category_endpoint(self, client, mock_user_id):
        """Test DELETE /api/category/{category_id} endpoint."""
        category_id = uuid4()

        with patch("routers.category.routers.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user_id

            with patch("routers.category.routers._delete_category") as mock_delete:
                mock_delete.return_value = None

                response = client.delete(
                    f"/api/category/{category_id}",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_204_NO_CONTENT
                mock_delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_categories_unauthorized_without_cookie(self, client):
        """Test GET /api/category/ without auth cookie returns 401."""
        response = client.get("/api/category/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_create_category_unauthorized_without_cookie(self, client):
        """Test POST /api/category/ without auth cookie returns 401."""
        response = client.post(
            "/api/category/",
            json={
                "name": "Food",
                "category_type": "expense",
                "description": "Food expenses",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

