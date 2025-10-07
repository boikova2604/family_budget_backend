from fastapi import FastAPI

from src.routers import Router
from src.utils.logger import get_logger
from src.utils.orjson import ORJSONResponse

logger = get_logger(__name__)


class App:
    def __init__(self) -> None:
        self._app = FastAPI(
            title="Family Budget API",
            description="Family Budget API",
            docs_url=None,
            redoc_url=None,
            default_response_class=ORJSONResponse,
        )
        self._register_routers()

    def _register_routers(self) -> None:
        for router, prefix, tags in Router.routers:
            self._app.include_router(router=router, prefix=prefix, tags=tags)

    @property
    def app(self) -> FastAPI:
        return self._app
