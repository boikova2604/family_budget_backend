from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import cors_cfg, jwt_cfg
from midleware.error_handler import ErrorHandlerMiddleware
from midleware.session_db import DBSessionMiddleware
from routers import Router
from utils.logger import get_logger
from utils.orjson import ORJSONResponse

logger = get_logger(__name__)


def _validate_configuration() -> None:
    """Validate application configuration on startup."""
    # Check JWT secret
    if jwt_cfg.jwt_secret == "your-secret-key":
        logger.warning(
            "JWT_SECRET is using default value! This is insecure for production."
        )
    if len(jwt_cfg.jwt_secret) < 32:
        logger.warning(
            "JWT_SECRET is too short. Consider using a longer secret (at least 32 characters)."
        )


class App:
    def __init__(self) -> None:
        # Validate configuration
        _validate_configuration()
        self._app = FastAPI(
            title="Family Budget API",
            description="Family Budget API",
            docs_url=None,
            redoc_url=None,
            openapi_url="/api/openapi.json",
            default_response_class=ORJSONResponse,
        )
        # Error handler middleware - must be first to catch all errors
        self._app.add_middleware(ErrorHandlerMiddleware)

        # Database session middleware - must be after error handler
        self._app.add_middleware(DBSessionMiddleware)

        # CORS with credentials for SPA
        self._app.add_middleware(
            CORSMiddleware,
            allow_origins=cors_cfg.allow_origins,
            allow_credentials=True,
            allow_methods=list(cors_cfg.allow_methods),
            allow_headers=list(cors_cfg.allow_headers),
        )
        self._register_routers()
        self._register_exception_handlers()

    def _register_exception_handlers(self) -> None:
        @self._app.exception_handler(RequestValidationError)
        async def validation_exception_handler(
            request: Request, exc: RequestValidationError
        ) -> JSONResponse:
            logger.warning(
                "Validation error on %s %s: %s | body=%s",
                request.method,
                request.url.path,
                exc.errors(),
                exc.body,
            )
            return JSONResponse(
                status_code=422,
                content={"detail": exc.errors()},
            )

    def _register_routers(self) -> None:
        for router, prefix, tags in Router.routers:
            # Apply global '/api' base path
            full_prefix = f"/api{prefix}" if prefix else "/api"
            self._app.include_router(router=router, prefix=full_prefix, tags=tags)

    @property
    def app(self) -> FastAPI:
        return self._app
