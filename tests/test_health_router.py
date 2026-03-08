"""Tests for health check router."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import status

from routers.health.router import (
    health_check,
    health_check_db,
    health_check_full,
    health_check_redis,
)


class TestHealthCheck:
    """Test cases for health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_success(self):
        """Test basic health check returns success."""
        result = await health_check()
        assert result.message == "Service is healthy"


class TestHealthCheckDB:
    """Test cases for database health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_db_success(self, mock_session):
        """Test database health check with successful connection."""
        mock_result = AsyncMock()
        mock_session.execute.return_value = mock_result
        mock_session.commit = AsyncMock()

        result = await health_check_db(mock_session)

        assert result.message == "Database connection is healthy"
        mock_session.execute.assert_called_once()
        mock_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_health_check_db_failure(self, mock_session):
        """Test database health check with connection failure."""
        mock_session.execute.side_effect = Exception("Database connection failed")
        mock_session.rollback = AsyncMock()

        with pytest.raises(Exception):
            await health_check_db(mock_session)

        mock_session.rollback.assert_called_once()


class TestHealthCheckRedis:
    """Test cases for Redis health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_redis_success(self):
        """Test Redis health check with successful connection."""
        mock_redis = AsyncMock()
        mock_redis.aget = AsyncMock(return_value=None)
        mock_redis.aset = AsyncMock()

        with patch(
            "routers.health.router.redis_manager", mock_redis, create=True
        ), patch.dict(
            "sys.modules",
            {"services.redis.rediska": MagicMock(redis_manager=mock_redis)},
        ):
            result = await health_check_redis()

        assert result.message == "Redis connection is healthy"

    @pytest.mark.asyncio
    async def test_health_check_redis_failure(self):
        """Test Redis health check with connection failure."""
        mock_redis = AsyncMock()
        mock_redis.aget = AsyncMock(side_effect=Exception("Redis connection failed"))

        with patch.dict(
            "sys.modules",
            {"services.redis.rediska": MagicMock(redis_manager=mock_redis)},
        ):
            with pytest.raises(Exception):
                await health_check_redis()


class TestHealthCheckFull:
    """Test cases for full health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check_full_all_healthy(self, mock_session):
        """Test full health check when all services are healthy."""
        mock_result = AsyncMock()
        mock_session.execute.return_value = mock_result
        mock_session.commit = AsyncMock()

        mock_redis = AsyncMock()
        mock_redis.aget = AsyncMock(return_value=b"ok")

        with patch.dict(
            "sys.modules",
            {"services.redis.rediska": MagicMock(redis_manager=mock_redis)},
        ):
            result = await health_check_full(mock_session)

        assert result.message == "All services are healthy"

    @pytest.mark.asyncio
    async def test_health_check_full_database_unhealthy(self, mock_session):
        """Test full health check when database is unhealthy."""
        mock_session.execute.side_effect = Exception("Database error")
        mock_session.rollback = AsyncMock()

        mock_redis = AsyncMock()
        mock_redis.aget = AsyncMock(return_value=b"ok")

        with patch.dict(
            "sys.modules",
            {"services.redis.rediska": MagicMock(redis_manager=mock_redis)},
        ):
            result = await health_check_full(mock_session)

        assert "database" in result.message.lower()
        assert "unhealthy" in result.message.lower()

    @pytest.mark.asyncio
    async def test_health_check_full_redis_unhealthy(self, mock_session):
        """Test full health check when Redis is unhealthy."""
        mock_result = AsyncMock()
        mock_session.execute.return_value = mock_result
        mock_session.commit = AsyncMock()

        mock_redis = AsyncMock()
        mock_redis.aget = AsyncMock(side_effect=Exception("Redis error"))

        with patch.dict(
            "sys.modules",
            {"services.redis.rediska": MagicMock(redis_manager=mock_redis)},
        ):
            result = await health_check_full(mock_session)

        assert "redis" in result.message.lower()
        assert "unhealthy" in result.message.lower()

