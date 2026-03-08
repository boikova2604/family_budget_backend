"""Tests for security module (JWT tokens)."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import HTTPException

from security.security import (
    create_access_token,
    create_refresh_token,
    hash_token,
    verify_refresh_token,
    verify_token,
)


class TestCreateAccessToken:
    """Test cases for create_access_token."""

    def test_creates_token_string(self):
        token = create_access_token(data={"sub": "user123"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_different_data_different_tokens(self):
        t1 = create_access_token(data={"sub": "user1"})
        t2 = create_access_token(data={"sub": "user2"})
        assert t1 != t2


class TestCreateRefreshToken:
    """Test cases for create_refresh_token."""

    def test_creates_token_string(self):
        token = create_refresh_token(data={"sub": "user123"})
        assert isinstance(token, str)
        assert len(token) > 0

    def test_contains_refresh_type(self):
        import jwt

        from config import jwt_cfg

        token = create_refresh_token(data={"sub": "user123"})
        payload = jwt.decode(
            token, jwt_cfg.jwt_secret, algorithms=[jwt_cfg.jwt_algorithm]
        )
        assert payload["type"] == "refresh"
        assert "jti" in payload

    def test_each_token_unique_jti(self):
        import jwt

        from config import jwt_cfg

        t1 = create_refresh_token(data={"sub": "user123"})
        t2 = create_refresh_token(data={"sub": "user123"})
        p1 = jwt.decode(t1, jwt_cfg.jwt_secret, algorithms=[jwt_cfg.jwt_algorithm])
        p2 = jwt.decode(t2, jwt_cfg.jwt_secret, algorithms=[jwt_cfg.jwt_algorithm])
        assert p1["jti"] != p2["jti"]


class TestHashToken:
    """Test cases for hash_token."""

    def test_returns_bytes(self):
        result = hash_token("some_token")
        assert isinstance(result, bytes)

    def test_same_input_same_hash(self):
        h1 = hash_token("token_abc")
        h2 = hash_token("token_abc")
        assert h1 == h2

    def test_different_input_different_hash(self):
        h1 = hash_token("token_1")
        h2 = hash_token("token_2")
        assert h1 != h2

    def test_hash_length(self):
        result = hash_token("test")
        assert len(result) == 32  # SHA-256 produces 32 bytes


class TestVerifyToken:
    """Test cases for verify_token."""

    @pytest.mark.asyncio
    async def test_valid_token(self):
        token = create_access_token(data={"sub": "user123"})
        token_hash = hash_token(token)

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=token_hash)

            result = await verify_token(token)
            assert result == "user123"

    @pytest.mark.asyncio
    async def test_invalid_token_string(self):
        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)

            with pytest.raises(HTTPException) as exc_info:
                await verify_token("invalid.token.string")
            assert exc_info.value.status_code == 401

    @pytest.mark.asyncio
    async def test_token_not_in_redis(self):
        token = create_access_token(data={"sub": "user123"})

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)

            with pytest.raises(HTTPException) as exc_info:
                await verify_token(token)
            assert exc_info.value.status_code == 401

    @pytest.mark.asyncio
    async def test_token_hash_mismatch(self):
        token = create_access_token(data={"sub": "user123"})

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(
                return_value=b"wrong_hash_bytes_here_1234567890"
            )

            with pytest.raises(HTTPException):
                await verify_token(token)


class TestVerifyRefreshToken:
    """Test cases for verify_refresh_token."""

    @pytest.mark.asyncio
    async def test_valid_refresh_token(self):
        token = create_refresh_token(data={"sub": "user123"})
        token_hash = hash_token(token)

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=token_hash)

            result = await verify_refresh_token(token)
            assert result["username"] == "user123"
            assert "jti" in result

    @pytest.mark.asyncio
    async def test_access_token_as_refresh_fails(self):
        """An access token (no type=refresh) should be rejected."""
        token = create_access_token(data={"sub": "user123"})

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=hash_token(token))

            with pytest.raises(HTTPException):
                await verify_refresh_token(token)

    @pytest.mark.asyncio
    async def test_refresh_token_not_in_redis(self):
        token = create_refresh_token(data={"sub": "user123"})

        with patch("security.security.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)

            with pytest.raises(HTTPException):
                await verify_refresh_token(token)
