"""Tests for auth DAL module."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.routers.auth.dal import UserDAL
from src.routers.auth.models import User


class TestUserDAL:
    """Test cases for UserDAL class."""

    @pytest.mark.asyncio
    async def test_create_user_success(self, user_dal, mock_session):
        """Test successful user creation."""
        # Arrange
        email = "test@example.com"
        password = "hashed_password"
        name = "Test"
        second_name = "User"
        
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.create_user(
            email=email,
            password=password,
            name=name,
            second_name=second_name
        )
        
        # Assert
        assert isinstance(result, User)
        assert result.email == email
        assert result.password == password
        assert result.name == name
        assert result.second_name == second_name
        mock_session.add.assert_called_once()
        mock_session.flush.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_by_id_success(self, user_dal, mock_session, sample_user):
        """Test successful user retrieval by ID."""
        # Arrange
        user_id = sample_user.id
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.get_user_by_id(user_id)
        
        # Assert
        assert result == sample_user
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found(self, user_dal, mock_session):
        """Test user not found by ID."""
        # Arrange
        user_id = uuid4()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.get_user_by_id(user_id)
        
        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_user_by_email_success(self, user_dal, mock_session, sample_user):
        """Test successful user retrieval by email."""
        # Arrange
        email = sample_user.email
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.get_user_by_email(email)
        
        # Assert
        assert result == sample_user
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_by_email_not_found(self, user_dal, mock_session):
        """Test user not found by email."""
        # Arrange
        email = "nonexistent@example.com"
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.get_user_by_email(email)
        
        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_update_user_password_success(self, user_dal, mock_session, sample_user):
        """Test successful password update."""
        # Arrange
        email = sample_user.email
        new_password_hash = "new_hashed_password"
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        # Act
        result = await user_dal.update_user_password(
            email=email,
            new_password_hash=new_password_hash
        )
        
        # Assert
        assert result == sample_user
        mock_session.execute.assert_called_once()
