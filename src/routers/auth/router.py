from uuid import UUID as _UUID

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import Response

from config import app_cfg, cookie_cfg
from database.dependencies import DbSession
from security.security import (
    ACCESS_TOKEN_EXPIRE_SECONDS,
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    hash_token,
    verify_refresh_token,
)
from services.redis.rediska import redis_manager
from utils.client_ip import get_client_ip
from utils.cookies import (
    clear_access_cookie,
    clear_refresh_cookie,
    set_access_cookie,
    set_refresh_cookie,
)
from utils.rate_limit import rate_limit
from utils.responses import api_responses

from .actions import _refresh_token, _sign_in, _sign_up, _verify_email
from .dal import UserDAL
from .schemas import (
    MessageResponse,
    RefreshTokenRequest,
    SingIn,
    SingUp,
    SingUpResponse,
    TokenResponse,
    VerifyEmail,
)

router = APIRouter()


@router.post(
    "/sign-up",
    responses=api_responses(SingUpResponse),
    status_code=status.HTTP_201_CREATED,
)
async def sign_up(body: SingUp, session: DbSession) -> SingUpResponse:
    return await _sign_up(body, session)


@router.post(
    "/sign-in", responses=api_responses(TokenResponse), status_code=status.HTTP_200_OK
)
async def sign_in(
    body: SingIn, session: DbSession, request: Request, response: Response
) -> TokenResponse:
    # Backward-compatible sign-in returns tokens, but also set cookies
    await rate_limit(
        f"rl:login:{body.email}",
        limit=app_cfg.login_rate_limit,
        window_seconds=app_cfg.login_rate_window_seconds,
    )
    tokens = await _sign_in(body, session)
    # ACCESS_TOKEN_EXPIRE_MINUTES is in seconds (jwt_cfg.jwt_exp), treat as seconds
    set_access_cookie(
        response, tokens.access_token, max_age=int(ACCESS_TOKEN_EXPIRE_SECONDS)
    )
    set_refresh_cookie(
        response,
        tokens.refresh_token,
        max_age=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )
    return tokens


@router.post(
    "/refresh-token",
    responses=api_responses(TokenResponse),
    status_code=status.HTTP_200_OK,
)
async def refresh_token(
    body: RefreshTokenRequest, session: DbSession, request: Request, response: Response
) -> TokenResponse:
    """Refresh access token using refresh token (legacy body-based)."""
    client_ip = get_client_ip(request)
    await rate_limit(
        f"rl:refresh:{client_ip}",
        limit=app_cfg.refresh_rate_limit,
        window_seconds=app_cfg.refresh_rate_window_seconds,
    )
    tokens = await _refresh_token(body, session)
    set_access_cookie(
        response, tokens.access_token, max_age=int(ACCESS_TOKEN_EXPIRE_SECONDS)
    )
    set_refresh_cookie(
        response,
        tokens.refresh_token,
        max_age=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )
    return tokens


@router.post(
    "/login",
    responses=api_responses(),
    status_code=status.HTTP_200_OK,
)
async def login(
    body: SingIn, session: DbSession, request: Request, response: Response
) -> dict:
    """Cookie-based login per SPA contract: sets HttpOnly access/refresh cookies."""
    await rate_limit(
        f"rl:login:{body.email}",
        limit=app_cfg.login_rate_limit,
        window_seconds=app_cfg.login_rate_window_seconds,
    )
    tokens = await _sign_in(body, session)
    set_access_cookie(
        response, tokens.access_token, max_age=int(ACCESS_TOKEN_EXPIRE_SECONDS)
    )
    set_refresh_cookie(
        response,
        tokens.refresh_token,
        max_age=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )
    return {"ok": True}


@router.post(
    "/refresh",
    responses=api_responses(),
    status_code=status.HTTP_200_OK,
)
async def refresh(session: DbSession, request: Request, response: Response) -> dict:
    """Refresh using HttpOnly refresh cookie; rotate refresh token and set new cookies."""
    client_ip = get_client_ip(request)
    await rate_limit(
        f"rl:refresh:{client_ip}",
        limit=app_cfg.refresh_rate_limit,
        window_seconds=app_cfg.refresh_rate_window_seconds,
    )
    refresh_cookie = request.cookies.get(cookie_cfg.refresh_cookie_name)
    if not refresh_cookie:
        clear_access_cookie(response)
        clear_refresh_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token"
        )

    try:
        token_data = await verify_refresh_token(refresh_cookie)
        user_id = token_data["username"]
    except Exception:
        clear_access_cookie(response)
        clear_refresh_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    # Issue new tokens and rotate
    access_token = create_access_token(data={"sub": user_id})
    refresh_token = create_refresh_token(data={"sub": user_id})

    await redis_manager.aset_tokens_pipelined(
        username=user_id,
        access_token_hash=hash_token(access_token),
        access_ttl=int(ACCESS_TOKEN_EXPIRE_SECONDS),
        refresh_token_hash=hash_token(refresh_token),
        refresh_ttl=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60),
    )

    set_access_cookie(response, access_token, max_age=int(ACCESS_TOKEN_EXPIRE_SECONDS))
    set_refresh_cookie(
        response, refresh_token, max_age=int(REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60)
    )
    return {"ok": True}


@router.post(
    "/logout",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout(session: DbSession, request: Request, response: Response) -> Response:
    """Revoke refresh on server and clear cookies."""
    user_id: str | None = None
    # Try to extract user_id from refresh cookie
    refresh_cookie = request.cookies.get(cookie_cfg.refresh_cookie_name)
    if refresh_cookie:
        try:
            token_data = await verify_refresh_token(refresh_cookie)
            user_id = token_data["username"]
        except Exception:
            user_id = None
    # Best-effort revocation
    if user_id:
        await redis_manager.adelete(f"refresh_token:{user_id}")
        await redis_manager.adelete(f"user:{user_id}:token_hash")

    clear_access_cookie(response)
    clear_refresh_cookie(response)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/me",
    responses=api_responses(),
    status_code=status.HTTP_200_OK,
)
async def me(session: DbSession, request: Request) -> dict:
    """Return the current user profile using access token cookie."""
    from dependencies import (
        get_current_user,
    )  # avoid circular import at module import

    user_id = await get_current_user(request)
    # Parse to UUID for DAL
    user = await UserDAL(session).get_user_by_id(user_id=_UUID(user_id))  # type: ignore[arg-type]
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )
    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.name,
        "second_name": user.second_name,
        "phone_number": user.phone_number,
        "is_verify": user.is_verify,
    }


@router.post(
    "/verify-email",
    responses=api_responses(MessageResponse),
    status_code=status.HTTP_200_OK,
)
async def verify_email(body: VerifyEmail, session: DbSession) -> MessageResponse:
    return await _verify_email(body, session)
