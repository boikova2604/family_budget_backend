"""Tests for auth actions module."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import HTTPException, status

from routers.auth.actions import (
    DEFAULT_CATEGORIES,
    _change_password,
    _refresh_token,
    _reset_password,
    _reset_password_request,
    _sign_in,
    _sign_up,
    _verify_email,
)
from routers.auth.schemas import (
    ChangePassword,
    RefreshTokenRequest,
    ResetPasswordForm,
    ResetPasswordRequest,
    VerifyEmail,
)


class TestSignUpAction:
    """Test cases for _sign_up action."""

    @pytest.mark.asyncio
    async def test_signup_success(self, mock_session, signup_data, sample_user):
        """Test successful user signup."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = None
        user_dal.create_user.return_value = sample_user

        mock_category_dal = AsyncMock()
        mock_category_dal.create_category = AsyncMock()

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch(
                "routers.category.dal.CategoryDAL",
                return_value=mock_category_dal,
            ),
            patch("routers.auth.actions.Hasher") as mock_hasher,
            patch(
                "routers.auth.actions.create_access_token",
                return_value="access_token",
            ),
            patch(
                "routers.auth.actions.create_refresh_token",
                return_value="refresh_token",
            ),
            patch("routers.auth.actions.redis_manager") as mock_redis,
            patch("routers.auth.actions.email_service") as mock_email,
        ):
            mock_hasher.return_value.get_password_hash.return_value = "hashed_password"
            mock_redis.aset_tokens_pipelined = AsyncMock()
            mock_redis.aset = AsyncMock()
            mock_email.send_verification = AsyncMock()

            # Act
            result = await _sign_up(signup_data, mock_session)

            # Assert
            assert result.email == sample_user.email
            assert result.name == sample_user.name
            assert result.second_name == sample_user.second_name
            assert result.access_token == "access_token"
            assert result.refresh_token == "refresh_token"
            user_dal.get_user_by_email.assert_called_once_with(email=signup_data.email)
            user_dal.create_user.assert_called_once()
            mock_redis.aset_tokens_pipelined.assert_called_once()
            assert mock_category_dal.create_category.call_count == len(
                DEFAULT_CATEGORIES
            )

    @pytest.mark.asyncio
    async def test_signup_email_exists(self, mock_session, signup_data, sample_user):
        """Test signup with existing email."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user

        with patch("routers.auth.actions.UserDAL", return_value=user_dal):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _sign_up(signup_data, mock_session)

            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Email is already exists" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_signup_user_creation_fails(self, mock_session, signup_data):
        """Test signup when user creation fails."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = None
        user_dal.create_user.return_value = None

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.Hasher") as mock_hasher,
        ):
            mock_hasher.return_value.get_password_hash.return_value = "hashed_password"

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _sign_up(signup_data, mock_session)

            assert exc_info.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
            assert "Something get wrong" in str(exc_info.value.detail)


class TestSignInAction:
    """Test cases for _sign_in action."""

    @pytest.mark.asyncio
    async def test_signin_success(self, mock_session, signin_data, sample_user):
        """Test successful user signin."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.Hasher") as mock_hasher,
            patch(
                "routers.auth.actions.create_access_token",
                return_value="access_token",
            ),
            patch(
                "routers.auth.actions.create_refresh_token",
                return_value="refresh_token",
            ),
            patch("routers.auth.actions.redis_manager") as mock_redis,
        ):
            mock_hasher.return_value.verify_password.return_value = True
            mock_redis.aset_tokens_pipelined = AsyncMock()

            # Act
            result = await _sign_in(signin_data, mock_session)

            # Assert
            assert result.access_token == "access_token"
            assert result.refresh_token == "refresh_token"
            assert result.token_type == "bearer"
            user_dal.get_user_by_email.assert_called_once_with(email=signin_data.email)
            mock_redis.aset_tokens_pipelined.assert_called_once()

    @pytest.mark.asyncio
    async def test_signin_user_not_found(self, mock_session, signin_data):
        """Test signin with non-existent user."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = None

        with patch("routers.auth.actions.UserDAL", return_value=user_dal):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _sign_in(signin_data, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_signin_invalid_password(
        self, mock_session, signin_data, sample_user
    ):
        """Test signin with invalid password."""
        # Arrange
        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.Hasher") as mock_hasher,
        ):
            mock_hasher.return_value.verify_password.return_value = False

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _sign_in(signin_data, mock_session)

            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid password" in str(exc_info.value.detail)


class TestVerifyEmailAction:
    """Test cases for _verify_email action."""

    @pytest.mark.asyncio
    async def test_verify_email_success(self, mock_session):
        """Test successful email verification."""
        # Arrange
        token = "verify_token_123"
        email = "test@example.com"
        body = VerifyEmail(token=token)

        with patch("routers.auth.actions.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=email.encode())
            mock_redis.adelete = AsyncMock()

            # Act
            result = await _verify_email(body, mock_session)

            # Assert
            assert result.message == "Successfully verify."
            mock_redis.aget.assert_called_once_with(f"email_verify:{token}")
            mock_redis.adelete.assert_called_once_with(f"email_verify:{token}")

    @pytest.mark.asyncio
    async def test_verify_email_invalid_token(self, mock_session):
        """Test email verification with invalid token."""
        # Arrange
        token = "invalid_token"
        body = VerifyEmail(token=token)

        with patch("routers.auth.actions.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _verify_email(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Token is invalid or expired" in str(exc_info.value.detail)


class TestChangePasswordAction:
    """Test cases for _change_password action."""

    @pytest.mark.asyncio
    async def test_change_password_success(self, mock_session, sample_user):
        """Test successful password change."""
        # Arrange
        user_email = "test@example.com"
        body = ChangePassword(old_password="old_password", new_password="new_password")

        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user
        user_dal.update_user_password = AsyncMock()

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.Hasher") as mock_hasher,
        ):
            mock_hasher.return_value.verify_password.return_value = True
            mock_hasher.return_value.get_password_hash.return_value = (
                "new_hashed_password"
            )

            # Act
            result = await _change_password(body, user_email, mock_session)

            # Assert
            assert result.message == "Successfully change password."
            user_dal.get_user_by_email.assert_called_once_with(email=user_email)
            user_dal.update_user_password.assert_called_once()

    @pytest.mark.asyncio
    async def test_change_password_user_not_found(self, mock_session):
        """Test password change with non-existent user."""
        # Arrange
        user_email = "nonexistent@example.com"
        body = ChangePassword(old_password="old_password", new_password="new_password")

        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = None

        with patch("routers.auth.actions.UserDAL", return_value=user_dal):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _change_password(body, user_email, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_change_password_invalid_old_password(
        self, mock_session, sample_user
    ):
        """Test password change with invalid old password."""
        # Arrange
        user_email = "test@example.com"
        body = ChangePassword(
            old_password="wrong_password", new_password="new_password"
        )

        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.Hasher") as mock_hasher,
        ):
            mock_hasher.return_value.verify_password.return_value = False

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _change_password(body, user_email, mock_session)

            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid old password" in str(exc_info.value.detail)


class TestResetPasswordRequestAction:
    """Test cases for _reset_password_request action."""

    @pytest.mark.asyncio
    async def test_reset_password_request_success(self, mock_session, sample_user):
        """Test successful password reset request."""
        # Arrange
        body = ResetPasswordRequest(email="test@example.com")

        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = sample_user

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.redis_manager") as mock_redis,
            patch("routers.auth.actions.email_service") as mock_email,
        ):
            mock_redis.aset = AsyncMock()
            mock_email.send_password_reset = AsyncMock()

            # Act
            result = await _reset_password_request(body, mock_session)

            # Assert
            assert result.message == "Reset password token sent."
            user_dal.get_user_by_email.assert_called_once_with(email=body.email)
            mock_redis.aset.assert_called_once()
            mock_email.send_password_reset.assert_called_once()

    @pytest.mark.asyncio
    async def test_reset_password_request_user_not_found(self, mock_session):
        """Test password reset request with non-existent user."""
        # Arrange
        body = ResetPasswordRequest(email="nonexistent@example.com")

        user_dal = AsyncMock()
        user_dal.get_user_by_email.return_value = None

        with patch("routers.auth.actions.UserDAL", return_value=user_dal):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _reset_password_request(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in str(exc_info.value.detail)


class TestResetPasswordAction:
    """Test cases for _reset_password action."""

    @pytest.mark.asyncio
    async def test_reset_password_success(self, mock_session):
        """Test successful password reset."""
        # Arrange
        token = "reset_token_123"
        email = "test@example.com"
        body = ResetPasswordForm(token=token, new_password="new_password")

        user_dal = AsyncMock()
        user_dal.update_user_password = AsyncMock()

        with (
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch("routers.auth.actions.redis_manager") as mock_redis,
            patch("routers.auth.actions.Hasher") as mock_hasher,
        ):
            mock_redis.aget = AsyncMock(return_value=email.encode())
            mock_redis.adelete = AsyncMock()
            mock_hasher.return_value.get_password_hash.return_value = (
                "new_hashed_password"
            )

            # Act
            result = await _reset_password(body, mock_session)

            # Assert
            assert result.message == "Successfully change password."
            mock_redis.aget.assert_called_once_with(f"password_reset:{token}")
            user_dal.update_user_password.assert_called_once()
            mock_redis.adelete.assert_called_once_with(f"password_reset:{token}")

    @pytest.mark.asyncio
    async def test_reset_password_invalid_token(self, mock_session):
        """Test password reset with invalid token."""
        # Arrange
        token = "invalid_token"
        body = ResetPasswordForm(token=token, new_password="new_password")

        with patch("routers.auth.actions.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=None)

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _reset_password(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "Token is invalid or expired" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_reset_password_empty_password(self, mock_session):
        """Test password reset with empty password."""
        # Arrange
        token = "reset_token_123"
        email = "test@example.com"
        body = ResetPasswordForm(token=token, new_password="")

        with patch("routers.auth.actions.redis_manager") as mock_redis:
            mock_redis.aget = AsyncMock(return_value=email.encode())

            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _reset_password(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
            assert "Password is empty" in str(exc_info.value.detail)


class TestRefreshTokenAction:
    """Test cases for _refresh_token action."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, mock_session, sample_user):
        """Test successful token refresh."""
        # Arrange
        refresh_token = "valid_refresh_token"
        body = RefreshTokenRequest(refresh_token=refresh_token)
        user_dal = AsyncMock()
        user_dal.get_user_by_id.return_value = sample_user

        with (
            patch(
                "routers.auth.actions.verify_refresh_token",
                new_callable=AsyncMock,
                return_value={"username": str(sample_user.id), "jti": "token_id"},
            ),
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
            patch(
                "routers.auth.actions.create_access_token",
                return_value="new_access_token",
            ),
            patch(
                "routers.auth.actions.create_refresh_token",
                return_value="new_refresh_token",
            ),
            patch("routers.auth.actions.redis_manager") as mock_redis,
        ):
            mock_redis.aset_tokens_pipelined = AsyncMock()

            # Act
            result = await _refresh_token(body, mock_session)

            # Assert
            assert result.access_token == "new_access_token"
            assert result.refresh_token == "new_refresh_token"
            assert result.token_type == "bearer"
            user_dal.get_user_by_id.assert_called_once()
            mock_redis.aset_tokens_pipelined.assert_called_once()

    @pytest.mark.asyncio
    async def test_refresh_token_invalid_token(self, mock_session):
        """Test token refresh with invalid refresh token."""
        # Arrange
        refresh_token = "invalid_refresh_token"
        body = RefreshTokenRequest(refresh_token=refresh_token)

        with patch(
            "routers.auth.actions.verify_refresh_token",
            side_effect=HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            ),
        ):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _refresh_token(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
            assert "Invalid refresh token" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_refresh_token_user_not_found(self, mock_session):
        """Test token refresh when user not found."""
        # Arrange
        refresh_token = "valid_refresh_token"
        body = RefreshTokenRequest(refresh_token=refresh_token)
        user_dal = AsyncMock()
        user_dal.get_user_by_id.return_value = None

        with (
            patch(
                "routers.auth.actions.verify_refresh_token",
                new_callable=AsyncMock,
                return_value={"username": "user_id_123", "jti": "token_id"},
            ),
            patch("routers.auth.actions.UserDAL", return_value=user_dal),
        ):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await _refresh_token(body, mock_session)

            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
            assert "User not found" in str(exc_info.value.detail)
