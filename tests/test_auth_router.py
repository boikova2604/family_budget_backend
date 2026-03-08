"""Tests for Auth router endpoints."""

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.auth.schemas import SingUpResponse, TokenResponse


class TestAuthRouter:
    """Test cases for Auth router endpoints (use app, client from conftest)."""

    @pytest.mark.asyncio
    async def test_sign_up_endpoint(self, client):
        """Test POST /api/auth/sign-up endpoint."""
        mock_response = SingUpResponse(
            email="test@example.com",
            name="Test",
            second_name="User",
            access_token="access_token",
            refresh_token="refresh_token",
        )
        with patch(
            "routers.auth.router._sign_up", new_callable=AsyncMock
        ) as mock_sign_up:
            mock_sign_up.return_value = mock_response

            response = client.post(
                "/api/auth/sign-up",
                json={
                    "email": "test@example.com",
                    "password": "testpassword123",
                    "name": "Test",
                    "second_name": "User",
                },
            )

            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["email"] == "test@example.com"
            assert data["name"] == "Test"
            assert "access_token" in data
            mock_sign_up.assert_called_once()

    @pytest.mark.asyncio
    async def test_sign_in_endpoint(self, client):
        """Test POST /api/auth/sign-in endpoint."""
        mock_tokens = TokenResponse(
            access_token="access_token",
            refresh_token="refresh_token",
            token_type="bearer",
        )
        with (
            patch("routers.auth.router.rate_limit", new_callable=AsyncMock),
            patch(
                "routers.auth.router._sign_in", new_callable=AsyncMock
            ) as mock_sign_in,
        ):
            mock_sign_in.return_value = mock_tokens

            response = client.post(
                "/api/auth/sign-in",
                json={"email": "test@example.com", "password": "testpassword123"},
            )

            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["access_token"] == "access_token"
            assert data["token_type"] == "bearer"
            mock_sign_in.assert_called_once()

    @pytest.mark.asyncio
    async def test_login_endpoint(self, client):
        """Test POST /api/auth/login endpoint (cookie-based SPA contract)."""
        mock_tokens = TokenResponse(
            access_token="access_token",
            refresh_token="refresh_token",
            token_type="bearer",
        )
        with (
            patch("routers.auth.router.rate_limit", new_callable=AsyncMock),
            patch(
                "routers.auth.router._sign_in", new_callable=AsyncMock
            ) as mock_sign_in,
        ):
            mock_sign_in.return_value = mock_tokens

            response = client.post(
                "/api/auth/login",
                json={"email": "test@example.com", "password": "testpassword123"},
            )

            assert response.status_code == status.HTTP_200_OK
            assert response.json() == {"ok": True}
            mock_sign_in.assert_called_once()

    @pytest.mark.asyncio
    async def test_logout_endpoint(self, client):
        """Test POST /api/auth/logout endpoint (no refresh cookie -> just clears cookies)."""
        with patch("routers.auth.router.redis_manager") as mock_redis:
            mock_redis.adelete = AsyncMock()
            response = client.post("/api/auth/logout")
            assert response.status_code == status.HTTP_204_NO_CONTENT

    @pytest.mark.asyncio
    async def test_me_endpoint_success(self, client):
        """Test GET /api/auth/me endpoint returns user profile."""
        user_id = str(uuid4())
        with patch(
            "dependencies.get_current_user", new_callable=AsyncMock
        ) as mock_get_user:
            mock_get_user.return_value = user_id
            with patch("routers.auth.router.UserDAL") as mock_dal_class:
                mock_user = type("User", (), {})()
                mock_user.id = user_id
                mock_user.email = "test@example.com"
                mock_user.name = "Test"
                mock_user.second_name = "User"
                mock_user.phone_number = None
                mock_user.is_verify = False
                mock_dal = AsyncMock()
                mock_dal.get_user_by_id = AsyncMock(return_value=mock_user)
                mock_dal_class.return_value = mock_dal

                response = client.get(
                    "/api/auth/me",
                    cookies={"access_token": "test_token"},
                )

                assert response.status_code == status.HTTP_200_OK
                data = response.json()
                assert data["email"] == "test@example.com"
                assert data["name"] == "Test"

    @pytest.mark.asyncio
    async def test_me_endpoint_unauthorized_no_cookie(self, client):
        """Test GET /api/auth/me without cookie returns 401."""
        response = client.get("/api/auth/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_verify_email_endpoint(self, client):
        """Test POST /api/auth/verify-email endpoint."""
        from routers.auth.schemas import MessageResponse

        mock_response = MessageResponse(message="Successfully verify.")
        with patch(
            "routers.auth.router._verify_email", new_callable=AsyncMock
        ) as mock_verify:
            mock_verify.return_value = mock_response

            response = client.post(
                "/api/auth/verify-email",
                json={"token": "verify_token_123"},
            )

            assert response.status_code == status.HTTP_200_OK
            assert response.json()["message"] == "Successfully verify."
            mock_verify.assert_called_once()
