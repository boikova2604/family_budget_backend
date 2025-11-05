"""Pytest configuration and fixtures for auth tests."""

import asyncio
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

# Import all models first to ensure they're registered with SQLAlchemy
# This must be done before importing anything that uses relationships
from routers.category.models import Category  # noqa: F401
from routers.transaction.models import Transaction  # noqa: F401
from routers.auth.models import User  # noqa: F401

from routers.auth.dal import UserDAL
from routers.auth.schemas import SingIn, SingUp


@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_session():
    """Mock AsyncSession for testing."""
    session = AsyncMock(spec=AsyncSession)
    session.execute = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    return session


@pytest.fixture
def user_dal(mock_session):
    """UserDAL instance with mocked session."""
    return UserDAL(session=mock_session)


@pytest.fixture
def sample_user():
    """Sample user data for testing."""
    # Create user instance without triggering relationships
    user = User.__new__(User)
    user.id = uuid4()
    user.email = "test@example.com"
    user.password = "hashed_password"
    user.name = "Test"
    user.second_name = "User"
    user.phone_number = "+10000000000"
    user.is_verify = False
    return user


@pytest.fixture
def signup_data():
    """Sample signup data."""
    return SingUp(
        email="test@example.com",
        password="testpassword123",
        name="Test",
        second_name="User",
    )


@pytest.fixture
def signin_data():
    """Sample signin data."""
    return SingIn(email="test@example.com", password="testpassword123")


@pytest.fixture
def mock_redis_manager():
    """Mock Redis manager for testing."""
    redis_mock = AsyncMock()
    redis_mock.aset_tokens_pipelined = AsyncMock()
    redis_mock.aget = AsyncMock()
    redis_mock.adelete = AsyncMock()
    return redis_mock
