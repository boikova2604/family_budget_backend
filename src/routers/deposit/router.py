from uuid import UUID

from fastapi import APIRouter, Request, status

from database.dependencies import DbSession
from dependencies import get_current_user
from routers.deposit.actions import _create_deposit, _delete_deposit, _get_deposits
from routers.deposit.schemas import DepositCreate, DepositListResponse, DepositResponse
from utils.responses import api_responses

router = APIRouter()


@router.get(
    "/",
    responses=api_responses(DepositListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_deposits(session: DbSession, request: Request) -> DepositListResponse:
    user_id = UUID(await get_current_user(request))
    return await _get_deposits(user_id, session)


@router.post(
    "/",
    responses=api_responses(DepositResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_deposit(
    body: DepositCreate, session: DbSession, request: Request
) -> DepositResponse:
    user_id = UUID(await get_current_user(request))
    return await _create_deposit(body, user_id, session)


@router.delete(
    "/{deposit_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_deposit(
    deposit_id: UUID, session: DbSession, request: Request
) -> None:
    user_id = UUID(await get_current_user(request))
    await _delete_deposit(deposit_id, user_id, session)
