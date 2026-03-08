"""Tests for rate_limit utility."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import HTTPException, status

from utils.rate_limit import rate_limit


class TestRateLimit:
    """Test cases for rate_limit function."""

    @pytest.mark.asyncio
    async def test_first_request_passes(self):
        """First request (no counter in Redis) should pass."""
        with patch("utils.rate_limit.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)
            mock_redis.aset = AsyncMock()

            await rate_limit("rl:test", limit=5, window_seconds=60)

            mock_redis.aset.assert_called_once()

    @pytest.mark.asyncio
    async def test_under_limit_passes(self):
        """Request under the limit should pass."""
        with patch("utils.rate_limit.redis_manager") as mock_redis:
            current_count = (3).to_bytes(4, "big")
            mock_redis.aget = AsyncMock(return_value=current_count)
            mock_redis.aset = AsyncMock()

            await rate_limit("rl:test", limit=5, window_seconds=60)

            mock_redis.aset.assert_called_once()

    @pytest.mark.asyncio
    async def test_at_limit_raises_429(self):
        """Request at the limit should raise 429."""
        with patch("utils.rate_limit.redis_manager") as mock_redis:
            current_count = (5).to_bytes(4, "big")
            mock_redis.aget = AsyncMock(return_value=current_count)

            with pytest.raises(HTTPException) as exc_info:
                await rate_limit("rl:test", limit=5, window_seconds=60)

            assert exc_info.value.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    @pytest.mark.asyncio
    async def test_over_limit_raises_429(self):
        """Request over the limit should raise 429."""
        with patch("utils.rate_limit.redis_manager") as mock_redis:
            current_count = (10).to_bytes(4, "big")
            mock_redis.aget = AsyncMock(return_value=current_count)

            with pytest.raises(HTTPException) as exc_info:
                await rate_limit("rl:test", limit=5, window_seconds=60)

            assert exc_info.value.status_code == status.HTTP_429_TOO_MANY_REQUESTS
            assert "Rate limit" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_increments_counter(self):
        """Counter should be incremented after passing."""
        with patch("utils.rate_limit.redis_manager") as mock_redis:
            current_count = (2).to_bytes(4, "big")
            mock_redis.aget = AsyncMock(return_value=current_count)
            mock_redis.aset = AsyncMock()

            await rate_limit("rl:test", limit=5, window_seconds=120)

            expected_new = (3).to_bytes(4, "big")
            mock_redis.aset.assert_called_once_with(
                "rl:test", expected_new, expire=120
            )
