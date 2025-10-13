from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from .config import cookie_cfg
from .main_schemas import User
from .security.security import verify_token


async def get_current_user(request: Request) -> str:
    token = request.cookies.get(cookie_cfg.access_cookie_name)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    return await verify_token(token)  # type: ignore[return-value]


VUser = Annotated[User, Depends(get_current_user)]
