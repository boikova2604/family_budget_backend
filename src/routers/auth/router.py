from fastapi import APIRouter, status

from ...database.dependencies import DbSession
from ...utils.responses import api_responses
from .actions import _refresh_token, _sign_in, _sign_up, _verify_email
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
async def sign_in(body: SingIn, session: DbSession) -> TokenResponse:
    return await _sign_in(body, session)


@router.post(
    "/refresh-token",
    responses=api_responses(TokenResponse),
    status_code=status.HTTP_200_OK,
)
async def refresh_token(body: RefreshTokenRequest, session: DbSession) -> TokenResponse:
    """Refresh access token using refresh token."""
    return await _refresh_token(body, session)


@router.post(
    "/verify-email",
    responses=api_responses(MessageResponse),
    status_code=status.HTTP_200_OK,
)
async def verify_email(body: VerifyEmail, session: DbSession) -> MessageResponse:
    return await _verify_email(body, session)
