"""Tests for cookie utility functions."""

from unittest.mock import MagicMock, patch

from utils.cookies import (
    clear_access_cookie,
    clear_refresh_cookie,
    set_access_cookie,
    set_refresh_cookie,
)


class TestSetAccessCookie:
    """Test cases for set_access_cookie."""

    def test_sets_cookie_with_correct_params(self):
        response = MagicMock()
        with patch("utils.cookies.cookie_cfg") as cfg:
            cfg.access_cookie_name = "access_token"
            cfg.secure = True
            cfg.samesite_access = "lax"
            cfg.access_path = "/api"
            cfg.domain = None

            set_access_cookie(response, "test_token", max_age=900)

            response.set_cookie.assert_called_once_with(
                key="access_token",
                value="test_token",
                httponly=True,
                secure=True,
                samesite="lax",
                path="/api",
                domain=None,
                max_age=900,
            )

    def test_sets_cookie_without_max_age(self):
        response = MagicMock()
        with patch("utils.cookies.cookie_cfg") as cfg:
            cfg.access_cookie_name = "access_token"
            cfg.secure = False
            cfg.samesite_access = "lax"
            cfg.access_path = "/api"
            cfg.domain = None

            set_access_cookie(response, "token_value")

            response.set_cookie.assert_called_once()
            call_kwargs = response.set_cookie.call_args.kwargs
            assert call_kwargs["max_age"] is None


class TestSetRefreshCookie:
    """Test cases for set_refresh_cookie."""

    def test_sets_cookie_with_strict_samesite(self):
        response = MagicMock()
        with patch("utils.cookies.cookie_cfg") as cfg:
            cfg.refresh_cookie_name = "refresh_token"
            cfg.secure = True
            cfg.samesite_refresh = "strict"
            cfg.refresh_path = "/api/auth"
            cfg.domain = "example.com"

            set_refresh_cookie(response, "refresh_val", max_age=86400)

            response.set_cookie.assert_called_once_with(
                key="refresh_token",
                value="refresh_val",
                httponly=True,
                secure=True,
                samesite="strict",
                path="/api/auth",
                domain="example.com",
                max_age=86400,
            )


class TestClearCookies:
    """Test cases for clear cookie functions."""

    def test_clear_access_cookie(self):
        response = MagicMock()
        with patch("utils.cookies.cookie_cfg") as cfg:
            cfg.access_cookie_name = "access_token"
            cfg.access_path = "/api"
            cfg.domain = None

            clear_access_cookie(response)

            response.delete_cookie.assert_called_once_with(
                key="access_token",
                path="/api",
                domain=None,
            )

    def test_clear_refresh_cookie(self):
        response = MagicMock()
        with patch("utils.cookies.cookie_cfg") as cfg:
            cfg.refresh_cookie_name = "refresh_token"
            cfg.refresh_path = "/api/auth"
            cfg.domain = None

            clear_refresh_cookie(response)

            response.delete_cookie.assert_called_once_with(
                key="refresh_token",
                path="/api/auth",
                domain=None,
            )
