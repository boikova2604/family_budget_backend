from fastapi import APIRouter, status

from src.database.dependencies import DbSession
from src.routers.auth.actions import _sign_in, _sign_up, _verify_email
from src.routers.auth.schemas import SingIn, SingUp, SingUpResponse, TokenResponse, VerifyEmail, MessageResponse
from src.utils.responses import api_responses

router = APIRouter()


@router.post("/sign-up", responses=api_responses(SingUpResponse), status_code=status.HTTP_201_CREATED)
async def sign_up(body: SingUp, session: DbSession) -> SingUpResponse:
    return await _sign_up(body, session)


@router.post("/sign-in", responses=api_responses(TokenResponse), status_code=status.HTTP_200_OK)
async def sign_in(body: SingIn, session: DbSession) -> TokenResponse:
    return await _sign_in(body, session)


@router.post("/verify-email", responses=api_responses(MessageResponse), status_code=status.HTTP_200_OK)
async def verify_email(body: VerifyEmail, session: DbSession) -> MessageResponse:
    return await _verify_email(body, session)