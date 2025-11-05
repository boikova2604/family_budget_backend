"""Tests for Category DAL module."""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from routers.category.dal import CategoryDAL
from routers.category.enums import CategoryType
from routers.category.models import Category


class TestCategoryDAL:
    """Test cases for CategoryDAL class."""

    @pytest.mark.asyncio
    async def test_create_category_success(self, mock_session):
        """Test successful category creation."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        name = "Food"
        category_type = CategoryType.EXPENSE
        user_id = uuid4()
        description = "Food expenses"

        # Act
        result = await category_dal.create_category(
            name=name,
            category_type=category_type,
            user_id=user_id,
            description=description,
        )

        # Assert
        assert isinstance(result, Category)
        assert result.name == name
        assert result.category_type == category_type
        assert result.user_id == user_id
        assert result.description == description
        mock_session.add.assert_called_once()
        mock_session.flush.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_category_by_id_success(self, mock_session):
        """Test successful category retrieval by ID."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        category_id = uuid4()
        user_id = uuid4()
        sample_category = Category(
            id=category_id,
            name="Test Category",
            category_type=CategoryType.INCOME,
            user_id=user_id,
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_category
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.get_category_by_id(category_id, user_id)

        # Assert
        assert result == sample_category
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_category_by_id_not_found(self, mock_session):
        """Test category not found by ID."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        category_id = uuid4()
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.get_category_by_id(category_id, user_id)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_categories_by_user(self, mock_session):
        """Test getting all categories for a user."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        user_id = uuid4()

        sample_categories = [
            Category(
                id=uuid4(),
                name="Category 1",
                category_type=CategoryType.INCOME,
                user_id=user_id,
            ),
            Category(
                id=uuid4(),
                name="Category 2",
                category_type=CategoryType.EXPENSE,
                user_id=user_id,
            ),
        ]

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = sample_categories
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.get_categories_by_user(user_id)

        # Assert
        assert len(result) == 2
        assert result == sample_categories

    @pytest.mark.asyncio
    async def test_update_category_success(self, mock_session):
        """Test successful category update."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        category_id = uuid4()
        user_id = uuid4()
        updated_category = Category(
            id=category_id,
            name="Updated Category",
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = updated_category
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.update_category(
            category_id=category_id,
            user_id=user_id,
            name="Updated Category",
        )

        # Assert
        assert result == updated_category
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_category_success(self, mock_session):
        """Test successful category deletion."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        category_id = uuid4()
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.rowcount = 1
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.delete_category(category_id, user_id)

        # Assert
        assert result is True
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_category_not_found(self, mock_session):
        """Test category deletion when not found."""
        # Arrange
        category_dal = CategoryDAL(session=mock_session)
        category_id = uuid4()
        user_id = uuid4()

        mock_result = MagicMock()
        mock_result.rowcount = 0
        mock_session.execute.return_value = mock_result

        # Act
        result = await category_dal.delete_category(category_id, user_id)

        # Assert
        assert result is False

