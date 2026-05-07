"""HTTP router for goals."""

from uuid import UUID

from fastapi import APIRouter, Query, Request, status

from database.dependencies import DbSession
from dependencies import get_current_user
from routers.goal.actions import (
    _create_goal,
    _delete_goal,
    _get_goal,
    _goal_diagnostics,
    _list_goals,
    _update_goal,
)
from routers.goal.schemas import (
    GoalCreate,
    GoalDiagnosticsResponse,
    GoalListResponse,
    GoalResponse,
    GoalUpdate,
)
from utils.responses import api_responses

router = APIRouter()


@router.get(
    "/diagnostics",
    responses=api_responses(GoalDiagnosticsResponse),
    status_code=status.HTTP_200_OK,
)
async def diagnostics(
    session: DbSession,
    request: Request,
    lookback_months: int = Query(3, ge=1, le=12),
) -> GoalDiagnosticsResponse:
    user_id = UUID(await get_current_user(request))
    return await _goal_diagnostics(user_id, session, lookback_months)


@router.get(
    "/",
    responses=api_responses(GoalListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_goals(session: DbSession, request: Request) -> GoalListResponse:
    user_id = UUID(await get_current_user(request))
    return await _list_goals(user_id, session)


@router.post(
    "/",
    responses=api_responses(GoalResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_goal(
    body: GoalCreate, session: DbSession, request: Request
) -> GoalResponse:
    user_id = UUID(await get_current_user(request))
    return await _create_goal(body, user_id, session)


@router.get(
    "/{goal_id}",
    responses=api_responses(GoalResponse),
    status_code=status.HTTP_200_OK,
)
async def get_goal(goal_id: UUID, session: DbSession, request: Request) -> GoalResponse:
    user_id = UUID(await get_current_user(request))
    return await _get_goal(goal_id, user_id, session)


@router.put(
    "/{goal_id}",
    responses=api_responses(GoalResponse),
    status_code=status.HTTP_200_OK,
)
async def update_goal(
    goal_id: UUID,
    body: GoalUpdate,
    session: DbSession,
    request: Request,
) -> GoalResponse:
    user_id = UUID(await get_current_user(request))
    return await _update_goal(goal_id, body, user_id, session)


@router.delete(
    "/{goal_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_goal(goal_id: UUID, session: DbSession, request: Request) -> None:
    user_id = UUID(await get_current_user(request))
    await _delete_goal(goal_id, user_id, session)
