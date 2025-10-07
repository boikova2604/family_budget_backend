from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from src.main_schemas import User
from src.security.security import verify_token


def get_current_user(request: Request) -> str:
    token = request.cookies.get("session_id")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    return verify_token(token)  # type: ignore[return-value]


VUser = Annotated[User, Depends(get_current_user)]
