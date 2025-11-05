"""Tests for Category actions module."""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException, status

from routers.category.actions import (
    _create_category,
    _delete_category,
    _get_categories,
    _get_category_by_id,
    _update_category,
)
from routers.category.enums import CategoryType
from routers.category.models import Category
from routers.category.schemas import CategoryCreate, CategoryUpdate


class TestCategoryActions:
    """Test cases for Category actions."""

    @pytest.mark.asyncio
    async def test_create_category_success(self, mock_session):
        """Test successful category creation."""
        # Arrange
        user_id = uuid4()
        body = CategoryCreate(
            name="Food", category_type=CategoryType.EXPENSE, description="Food expenses"
        )

        # Mock UserDAL
        mock_user = MagicMock()
        mock_user.id = user_id

        # Mock CategoryDAL
        created_category = Category(
            id=uuid4(),
            name=body.name,
            category_type=body.category_type,
            user_id=user_id,
            description=body.description,
        )

        with pytest.patch("routers.category.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=mock_user)
            mock_user_dal_class.return_value = mock_user_dal

            with pytest.patch(
                "routers.category.actions.CategoryDAL"
            ) as mock_category_dal_class:
                mock_category_dal = AsyncMock()
                mock_category_dal.get_category_by_name = AsyncMock(return_value=None)
                mock_category_dal.create_category = AsyncMock(
                    return_value=created_category
                )
                mock_category_dal_class.return_value = mock_category_dal

                # Act
                result = await _create_category(body, user_id, mock_session)

                # Assert
                assert result.id == created_category.id
                assert result.name == body.name
                assert result.category_type == body.category_type
                mock_category_dal.get_category_by_name.assert_called_once()
                mock_category_dal.create_category.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_category_user_not_found(self, mock_session):
        """Test category creation when user not found."""
        # Arrange
        user_id = uuid4()
        body = CategoryCreate(name="Food", category_type=CategoryType.EXPENSE)

        with pytest.patch("routers.category.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=None)
            mock_user_dal_class.return_value = mock_user_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _create_category(body, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_create_category_duplicate_name(self, mock_session):
        """Test category creation with duplicate name."""
        # Arrange
        user_id = uuid4()
        body = CategoryCreate(name="Food", category_type=CategoryType.EXPENSE)

        existing_category = Category(
            id=uuid4(), name="Food", category_type=CategoryType.EXPENSE, user_id=user_id
        )

        mock_user = MagicMock()
        mock_user.id = user_id

        with pytest.patch("routers.category.actions.UserDAL") as mock_user_dal_class:
            mock_user_dal = AsyncMock()
            mock_user_dal.get_user_by_id = AsyncMock(return_value=mock_user)
            mock_user_dal_class.return_value = mock_user_dal

            with pytest.patch(
                "routers.category.actions.CategoryDAL"
            ) as mock_category_dal_class:
                mock_category_dal = AsyncMock()
                mock_category_dal.get_category_by_name = AsyncMock(
                    return_value=existing_category
                )
                mock_category_dal_class.return_value = mock_category_dal

                # Act & Assert
                with pytest.raises(HTTPException) as exc_info:
                    await _create_category(body, user_id, mock_session)

                assert exc_info.value.status_code == status.HTTP_409_CONFLICT
                assert "already exists" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_get_categories_success(self, mock_session):
        """Test successful retrieval of categories."""
        # Arrange
        user_id = uuid4()
        categories = [
            Category(
                id=uuid4(),
                name="Food",
                category_type=CategoryType.EXPENSE,
                user_id=user_id,
            ),
            Category(
                id=uuid4(),
                name="Salary",
                category_type=CategoryType.INCOME,
                user_id=user_id,
            ),
        ]

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.get_categories_by_user = AsyncMock(return_value=categories)
            mock_category_dal_class.return_value = mock_category_dal

            # Act
            result = await _get_categories(user_id, mock_session)

            # Assert
            assert result.total == 2
            assert len(result.categories) == 2
            assert result.categories[0].name == "Food"

    @pytest.mark.asyncio
    async def test_get_category_by_id_success(self, mock_session):
        """Test successful retrieval of category by ID."""
        # Arrange
        category_id = uuid4()
        user_id = uuid4()
        category = Category(
            id=category_id,
            name="Food",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.get_category_by_id = AsyncMock(return_value=category)
            mock_category_dal_class.return_value = mock_category_dal

            # Act
            result = await _get_category_by_id(category_id, user_id, mock_session)

            # Assert
            assert result.id == category_id
            assert result.name == "Food"

    @pytest.mark.asyncio
    async def test_get_category_by_id_not_found(self, mock_session):
        """Test category retrieval when not found."""
        # Arrange
        category_id = uuid4()
        user_id = uuid4()

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.get_category_by_id = AsyncMock(return_value=None)
            mock_category_dal_class.return_value = mock_category_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _get_category_by_id(category_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_update_category_success(self, mock_session):
        """Test successful category update."""
        # Arrange
        category_id = uuid4()
        user_id = uuid4()
        body = CategoryUpdate(name="Updated Food")

        updated_category = Category(
            id=category_id,
            name="Updated Food",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.update_category = AsyncMock(return_value=updated_category)
            mock_category_dal_class.return_value = mock_category_dal

            # Act
            result = await _update_category(category_id, body, user_id, mock_session)

            # Assert
            assert result.name == "Updated Food"
            mock_category_dal.update_category.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_category_success(self, mock_session):
        """Test successful category deletion."""
        # Arrange
        category_id = uuid4()
        user_id = uuid4()

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.delete_category = AsyncMock(return_value=True)
            mock_category_dal_class.return_value = mock_category_dal

            # Act
            await _delete_category(category_id, user_id, mock_session)

            # Assert
            mock_category_dal.delete_category.assert_called_once_with(
                category_id, user_id
            )

    @pytest.mark.asyncio
    async def test_delete_category_not_found(self, mock_session):
        """Test category deletion when not found."""
        # Arrange
        category_id = uuid4()
        user_id = uuid4()

        with pytest.patch(
            "routers.category.actions.CategoryDAL"
        ) as mock_category_dal_class:
            mock_category_dal = AsyncMock()
            mock_category_dal.delete_category = AsyncMock(return_value=False)
            mock_category_dal_class.return_value = mock_category_dal

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _delete_category(category_id, user_id, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

