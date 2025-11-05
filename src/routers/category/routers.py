"""Category router for managing budget categories."""

from uuid import UUID

from fastapi import APIRouter, Query, Request, status

from database.dependencies import DbSession
from src.dependencies import get_current_user
from routers.category.actions import (
    _create_category,
    _delete_category,
    _get_categories,
    _get_category_by_id,
    _update_category,
)
from routers.category.schemas import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
)
from utils.responses import api_responses

router = APIRouter()


@router.post(
    "/",
    responses=api_responses(CategoryResponse),
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    body: CategoryCreate, session: DbSession, request: Request
) -> CategoryResponse:
    """Create a new category for the current user."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _create_category(body, user_id, session)


@router.get(
    "/",
    responses=api_responses(CategoryListResponse),
    status_code=status.HTTP_200_OK,
)
async def list_categories(
    session: DbSession,
    request: Request,
    category_type: str | None = Query(None, description="Filter by category type"),
) -> CategoryListResponse:
    """Get all categories for the current user."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _get_categories(user_id, session, category_type)


@router.get(
    "/{category_id}",
    responses=api_responses(CategoryResponse),
    status_code=status.HTTP_200_OK,
)
async def get_category(
    category_id: UUID, session: DbSession, request: Request
) -> CategoryResponse:
    """Get a specific category by ID."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _get_category_by_id(category_id, user_id, session)


@router.put(
    "/{category_id}",
    responses=api_responses(CategoryResponse),
    status_code=status.HTTP_200_OK,
)
async def update_category(
    category_id: UUID,
    body: CategoryUpdate,
    session: DbSession,
    request: Request,
) -> CategoryResponse:
    """Update a category."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    return await _update_category(category_id, body, user_id, session)


@router.delete(
    "/{category_id}",
    responses=api_responses(),
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_category(
    category_id: UUID, session: DbSession, request: Request
) -> None:
    """Delete a category."""
    user_id_str = await get_current_user(request)
    user_id = UUID(user_id_str)
    await _delete_category(category_id, user_id, session)
