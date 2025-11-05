"""Tests for error handler middleware."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from midleware.error_handler import ErrorHandlerMiddleware


class TestErrorHandlerMiddleware:
    """Test cases for ErrorHandlerMiddleware."""

    @pytest.mark.asyncio
    async def test_successful_request(self):
        """Test that successful requests pass through without modification."""
        middleware = ErrorHandlerMiddleware(app=MagicMock())
        request = MagicMock(spec=Request)
        request.method = "GET"
        request.url.path = "/test"

        response = MagicMock()
        response.status_code = 200

        async def call_next(request):
            return response

        result = await middleware.dispatch(request, call_next)

        assert result == response

    @pytest.mark.asyncio
    async def test_sqlalchemy_error_handling(self):
        """Test that SQLAlchemy errors are caught and handled."""
        middleware = ErrorHandlerMiddleware(app=MagicMock())
        request = MagicMock(spec=Request)
        request.method = "GET"
        request.url.path = "/test"

        async def call_next(request):
            raise SQLAlchemyError("Database connection failed")

        result = await middleware.dispatch(request, call_next)

        assert isinstance(result, JSONResponse)
        assert result.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR

        # Check response content
        import json

        content = json.loads(result.body.decode())
        assert "detail" in content
        assert content["error_type"] == "database_error"

    @pytest.mark.asyncio
    async def test_generic_exception_handling(self):
        """Test that generic exceptions are caught and handled."""
        middleware = ErrorHandlerMiddleware(app=MagicMock())
        request = MagicMock(spec=Request)
        request.method = "POST"
        request.url.path = "/api/test"

        async def call_next(request):
            raise ValueError("Something went wrong")

        result = await middleware.dispatch(request, call_next)

        assert isinstance(result, JSONResponse)
        assert result.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR

        # Check response content
        import json

        content = json.loads(result.body.decode())
        assert "detail" in content
        assert content["error_type"] == "internal_error"

    @pytest.mark.asyncio
    async def test_error_logging(self):
        """Test that errors are properly logged."""
        middleware = ErrorHandlerMiddleware(app=MagicMock())
        request = MagicMock(spec=Request)
        request.method = "GET"
        request.url.path = "/test"

        async def call_next(request):
            raise Exception("Test error")

        with patch("midleware.error_handler.logger") as mock_logger:
            await middleware.dispatch(request, call_next)
            mock_logger.error.assert_called_once()

