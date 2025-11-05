"""Global error handler middleware for FastAPI application."""

import traceback
from typing import Any

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.base import BaseHTTPMiddleware

from utils.logger import get_logger
from utils.responses_schemas import InternalError

logger = get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware for handling unhandled exceptions globally."""

    async def dispatch(self, request: Request, call_next: Any) -> Any:
        """Handle exceptions and return appropriate responses."""
        try:
            response = await call_next(request)
            return response
        except HTTPException:
            # Let FastAPI handle HTTP exceptions
            raise
        except SQLAlchemyError as e:
            logger.error(
                f"Database error on {request.method} {request.url.path}: {e}",
                exc_info=True,
            )
            error_response = InternalError(
                detail="Database operation failed",
                error_type="database_error",
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=error_response.model_dump(),
            )
        except Exception as e:
            logger.error(
                f"Unhandled exception on {request.method} {request.url.path}: {e}",
                exc_info=True,
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "traceback": traceback.format_exc(),
                },
            )
            error_response = InternalError(
                detail="An internal server error occurred",
                error_type="internal_error",
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=error_response.model_dump(),
            )

