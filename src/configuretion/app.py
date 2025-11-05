from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import cors_cfg
from midleware.error_handler import ErrorHandlerMiddleware
from midleware.session_db import DBSessionMiddleware
from routers import Router
from utils.logger import get_logger
from utils.orjson import ORJSONResponse

logger = get_logger(__name__)


class App:
    def __init__(self) -> None:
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

    def _register_routers(self) -> None:
        for router, prefix, tags in Router.routers:
            # Apply global '/api' base path (left to external)
            self._app.include_router(router=router, prefix=prefix, tags=tags)

    @property
    def app(self) -> FastAPI:
        return self._app
