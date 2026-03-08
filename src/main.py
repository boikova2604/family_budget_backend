import os
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from configuretion.app import App
from utils.responses import api_responses

app = App().app

# Get credentials from environment variables
DOCS_USERNAME = os.getenv("DOCS_USERNAME", "admin")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "admin")


def get_current_username(
    credentials: HTTPBasicCredentials = Depends(HTTPBasic()),
) -> str:
    correct_username = secrets.compare_digest(credentials.username, DOCS_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, DOCS_PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@app.get(path="/api/docs", response_class=HTMLResponse, responses=api_responses())
async def get_docs(username: str = Depends(get_current_username)) -> HTMLResponse:
    return get_swagger_ui_html(openapi_url="/api/openapi.json", title="docs")


@app.api_route(
    "/{path:path}", methods=["GET", "POST", "PUT", "DELETE"], responses=api_responses()
)  # type: ignore[misc]
async def catch_all(path: str) -> None:
    raise HTTPException(status_code=404, detail="Not Found")
