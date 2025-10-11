from fastapi import HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

from .configuretion.app import App
from .utils.responses import api_responses

app = App().app


@app.get(path="/api/docs", response_class=HTMLResponse, responses=api_responses())  # type: ignore[misc]
async def get_docs() -> HTMLResponse:
    return get_swagger_ui_html(openapi_url="/api/openapi.json", title="docs")


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])  # type: ignore[misc]
async def catch_all(path: str) -> None:
    raise HTTPException(status_code=404, detail="Not Found")
