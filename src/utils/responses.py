from typing import Any

from fastapi import status
from pydantic import BaseModel

from utils.responses_schemas import (
    BadRequestError,
    ForbiddenError,
    InternalError,
    NotFoundError,
    SuccessResponse,
    TooManyRequestsError,
    UnauthorizedError,
)

# Export SuccessResponse for convenience
__all__ = ["api_responses", "SuccessResponse"]


def api_responses(
    success_model: type[BaseModel] | None = None,
    *extra_responses: dict[int, dict[str, Any] | type[BaseModel]],
) -> dict[int, dict[str, Any]]:
    responses = {
        status.HTTP_400_BAD_REQUEST: {
            "description": "Bad Request",
            "model": BadRequestError,
        },
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Unauthorized",
            "model": UnauthorizedError,
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Forbidden",
            "model": ForbiddenError,
        },
        status.HTTP_404_NOT_FOUND: {"description": "Not Found", "model": NotFoundError},
        status.HTTP_429_TOO_MANY_REQUESTS: {
            "description": "Too Many Requests",
            "model": TooManyRequestsError,
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "description": "Internal Error",
            "model": InternalError,
        },
    }

    if success_model:
        responses[200] = {"description": "Successful Response", "model": success_model}

    for item in extra_responses:
        for code, content in item.items():
            if isinstance(content, type) and issubclass(content, BaseModel):
                responses[code] = {"description": content.__name__, "model": content}
            else:
                responses[code] = content

    return responses
