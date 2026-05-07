"""HTTP router for recurring budget entries."""

from uuid import UUID

from fastapi import APIRouter, Query, Request, status

from database.dependencies import DbSession
from dependencies import get_current_user
from routers.recurring.actions import (
    _create_recurring,
    _delete_override,
    _delete_recurring,
    _get_recurring,
    _list_recurring,
    _monthly_plan,
    _update_recurring,
    _upsert_override,
    parse_year_month_param,
)
from routers.recurring.schemas import (
    MonthlyPlanResponse,
    RecurringCreate,
    RecurringListResponse,
    RecurringOverrideUpsert,
    RecurringResponse,
    RecurringUpdate,
)
from utils.responses import api_responses

router = APIRouter()


@router.get(
    "/monthly-plan",
    responses=api_responses(MonthlyPlanResponse),
    status_code=status.HTTP_200_OK,
)
async def monthly_plan(
    session: DbSession,
    request: Request,
    month: str = Query(..., description="Month YYYY-MM"),
) -> MonthlyPlanResponse:
    user_id = UUID(await get_current_user(request))
    month_first = parse_year_month_param(month)
    return await _monthly_plan(user_id, session, month_first)


@router.get(
    "/",
    responses=api_responses(RecurringListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_recurring(session: DbSession, request: Request) -> RecurringListResponse:
    user_id = UUID(await get_current_user(request))
    return await _list_recurring(user_id, session)


@router.post(
    "/",
    responses=api_responses(RecurringResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_recurring(
    body: RecurringCreate, session: DbSession, request: Request
) -> RecurringResponse:
    user_id = UUID(await get_current_user(request))
    return await _create_recurring(body, user_id, session)


@router.get(
    "/{recurring_id}",
    responses=api_responses(RecurringResponse),
    status_code=status.HTTP_200_OK,
)
async def get_recurring(
    recurring_id: UUID, session: DbSession, request: Request
) -> RecurringResponse:
    user_id = UUID(await get_current_user(request))
    return await _get_recurring(recurring_id, user_id, session)


@router.put(
    "/{recurring_id}",
    responses=api_responses(RecurringResponse),
    status_code=status.HTTP_200_OK,
)
async def update_recurring(
    recurring_id: UUID,
    body: RecurringUpdate,
    session: DbSession,
    request: Request,
) -> RecurringResponse:
    user_id = UUID(await get_current_user(request))
    return await _update_recurring(recurring_id, body, user_id, session)


@router.delete(
    "/{recurring_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_recurring(
    recurring_id: UUID, session: DbSession, request: Request
) -> None:
    user_id = UUID(await get_current_user(request))
    await _delete_recurring(recurring_id, user_id, session)


@router.put(
    "/{recurring_id}/overrides/{year_month}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def put_override(
    recurring_id: UUID,
    year_month: str,
    body: RecurringOverrideUpsert,
    session: DbSession,
    request: Request,
) -> None:
    user_id = UUID(await get_current_user(request))
    await _upsert_override(recurring_id, year_month, body, user_id, session)


@router.delete(
    "/{recurring_id}/overrides/{year_month}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_override(
    recurring_id: UUID,
    year_month: str,
    session: DbSession,
    request: Request,
) -> None:
    user_id = UUID(await get_current_user(request))
    await _delete_override(recurring_id, year_month, user_id, session)
