"""Tests for auth schemas module."""

import pytest
from pydantic import ValidationError

from src.routers.auth.schemas import (
    SingUp,
    SingUpResponse,
    SingIn,
    TokenResponse,
    MessageResponse,
    ChangePassword,
    ResetPasswordRequest,
    ResetPasswordForm,
    VerifyEmail,
)


class TestSingUpSchema:
    """Test cases for SingUp schema."""

    def test_valid_singup_data(self):
        """Test valid signup data."""
        data = {
            "email": "test@example.com",
            "password": "testpassword123",
            "name": "Test",
            "second_name": "User"
        }
        signup = SingUp(**data)
        
        assert signup.email == "test@example.com"
        assert signup.password == "testpassword123"
        assert signup.name == "Test"
        assert signup.second_name == "User"

    def test_singup_without_optional_fields(self):
        """Test signup without optional fields."""
        data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }
        signup = SingUp(**data)
        
        assert signup.email == "test@example.com"
        assert signup.password == "testpassword123"
        assert signup.name is None
        assert signup.second_name is None

    def test_invalid_email(self):
        """Test invalid email format."""
        data = {
            "email": "invalid-email",
            "password": "testpassword123"
        }
        
        with pytest.raises(ValidationError):
            SingUp(**data)

    def test_missing_required_fields(self):
        """Test missing required fields."""
        data = {"email": "test@example.com"}
        
        with pytest.raises(ValidationError):
            SingUp(**data)


class TestSingUpResponseSchema:
    """Test cases for SingUpResponse schema."""

    def test_valid_response_data(self):
        """Test valid response data."""
        data = {
            "email": "test@example.com",
            "name": "Test",
            "second_name": "User",
            "access_token": "access_token_123",
            "refresh_token": "refresh_token_123"
        }
        response = SingUpResponse(**data)
        
        assert response.email == "test@example.com"
        assert response.name == "Test"
        assert response.second_name == "User"
        assert response.access_token == "access_token_123"
        assert response.refresh_token == "refresh_token_123"


class TestSingInSchema:
    """Test cases for SingIn schema."""

    def test_valid_signin_data(self):
        """Test valid signin data."""
        data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }
        signin = SingIn(**data)
        
        assert signin.email == "test@example.com"
        assert signin.password == "testpassword123"

    def test_invalid_email(self):
        """Test invalid email format."""
        data = {
            "email": "invalid-email",
            "password": "testpassword123"
        }
        
        with pytest.raises(ValidationError):
            SingIn(**data)


class TestTokenResponseSchema:
    """Test cases for TokenResponse schema."""

    def test_valid_token_response(self):
        """Test valid token response."""
        data = {
            "access_token": "access_token_123",
            "refresh_token": "refresh_token_123",
            "token_type": "bearer"
        }
        response = TokenResponse(**data)
        
        assert response.access_token == "access_token_123"
        assert response.refresh_token == "refresh_token_123"
        assert response.token_type == "bearer"

    def test_default_token_type(self):
        """Test default token type."""
        data = {
            "access_token": "access_token_123",
            "refresh_token": "refresh_token_123"
        }
        response = TokenResponse(**data)
        
        assert response.token_type == "bearer"


class TestMessageResponseSchema:
    """Test cases for MessageResponse schema."""

    def test_valid_message_response(self):
        """Test valid message response."""
        data = {"message": "Success message"}
        response = MessageResponse(**data)
        
        assert response.message == "Success message"


class TestChangePasswordSchema:
    """Test cases for ChangePassword schema."""

    def test_valid_change_password_data(self):
        """Test valid change password data."""
        data = {
            "old_password": "oldpassword123",
            "new_password": "newpassword123"
        }
        change_password = ChangePassword(**data)
        
        assert change_password.old_password == "oldpassword123"
        assert change_password.new_password == "newpassword123"


class TestResetPasswordRequestSchema:
    """Test cases for ResetPasswordRequest schema."""

    def test_valid_reset_request_data(self):
        """Test valid reset request data."""
        data = {"email": "test@example.com"}
        reset_request = ResetPasswordRequest(**data)
        
        assert reset_request.email == "test@example.com"


class TestResetPasswordFormSchema:
    """Test cases for ResetPasswordForm schema."""

    def test_valid_reset_form_data(self):
        """Test valid reset form data."""
        data = {
            "token": "reset_token_123",
            "new_password": "newpassword123"
        }
        reset_form = ResetPasswordForm(**data)
        
        assert reset_form.token == "reset_token_123"
        assert reset_form.new_password == "newpassword123"


class TestVerifyEmailSchema:
    """Test cases for VerifyEmail schema."""

    def test_valid_verify_email_data(self):
        """Test valid verify email data."""
        data = {"token": "verify_token_123"}
        verify_email = VerifyEmail(**data)
        
        assert verify_email.token == "verify_token_123"
