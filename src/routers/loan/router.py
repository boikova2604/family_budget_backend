from uuid import UUID

from fastapi import APIRouter, Request, status

from database.dependencies import DbSession
from dependencies import get_current_user
from routers.loan.actions import _create_loan, _delete_loan, _get_loans
from routers.loan.schemas import LoanCreate, LoanListResponse, LoanResponse
from utils.responses import api_responses

router = APIRouter()


@router.get(
    "/",
    responses=api_responses(LoanListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_loans(session: DbSession, request: Request) -> LoanListResponse:
    user_id = UUID(await get_current_user(request))
    return await _get_loans(user_id, session)


@router.post(
    "/",
    responses=api_responses(LoanResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_loan(
    body: LoanCreate, session: DbSession, request: Request
) -> LoanResponse:
    user_id = UUID(await get_current_user(request))
    return await _create_loan(body, user_id, session)


@router.delete(
    "/{loan_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_loan(
    loan_id: UUID, session: DbSession, request: Request
) -> None:
    user_id = UUID(await get_current_user(request))
    await _delete_loan(loan_id, user_id, session)
