"""Business logic actions for Category operations."""

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from config import app_cfg
from routers.auth.dal import UserDAL
from routers.category.dal import CategoryDAL
from routers.category.schemas import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
)
from utils.logger import get_logger

logger = get_logger(__name__)


async def _create_category(
    body: CategoryCreate, user_id: UUID, session: AsyncSession
) -> CategoryResponse:
    """Create a new category for the user.

    Args:
        body: Category creation data
        user_id: ID of the user creating the category
        session: Database session

    Returns:
        Created category response

    Raises:
        HTTPException: If user not found or category creation fails
    """
    user_dal = UserDAL(session=session)
    user = await user_dal.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    category_dal = CategoryDAL(session=session)
    # Check if category with same name already exists for this user
    existing_category = await category_dal.get_category_by_name(
        name=body.name, user_id=user_id, category_type=body.category_type
    )
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Category with name '{body.name}' already exists",
        )

    category = await category_dal.create_category(
        name=body.name,
        category_type=body.category_type,
        user_id=user_id,
        description=body.description,
    )

    if not category:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create category",
        )

    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        category_type=category.category_type,
        user_id=category.user_id,
    )


async def _get_categories(
    user_id: UUID,
    session: AsyncSession,
    category_type: str | None = None,
) -> CategoryListResponse:
    """Get all categories for the user.

    Args:
        user_id: User ID
        session: Database session
        category_type: Optional category type filter

    Returns:
        List of categories with total count
    """
    from routers.category.enums import CategoryType

    category_dal = CategoryDAL(session=session)
    filter_type = CategoryType(category_type) if category_type else None
    categories = await category_dal.get_categories_by_user(
        user_id=user_id, category_type=filter_type
    )

    return CategoryListResponse(
        categories=[
            CategoryResponse(
                id=cat.id,
                name=cat.name,
                description=cat.description,
                category_type=cat.category_type,
                user_id=cat.user_id,
            )
            for cat in categories
        ],
        total=len(categories),
    )


async def _get_category_by_id(
    category_id: UUID, user_id: UUID, session: AsyncSession
) -> CategoryResponse:
    """Get a category by ID.

    Args:
        category_id: Category ID
        user_id: User ID to verify ownership
        session: Database session

    Returns:
        Category response

    Raises:
        HTTPException: If category not found
    """
    category_dal = CategoryDAL(session=session)
    category = await category_dal.get_category_by_id(category_id, user_id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        category_type=category.category_type,
        user_id=category.user_id,
    )


async def _update_category(
    category_id: UUID,
    body: CategoryUpdate,
    user_id: UUID,
    session: AsyncSession,
) -> CategoryResponse:
    """Update a category.

    Args:
        category_id: Category ID
        body: Category update data
        user_id: User ID to verify ownership
        session: Database session

    Returns:
        Updated category response

    Raises:
        HTTPException: If category not found
    """
    category_dal = CategoryDAL(session=session)
    category = await category_dal.update_category(
        category_id=category_id,
        user_id=user_id,
        name=body.name,
        description=body.description,
        category_type=body.category_type,
    )

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    return CategoryResponse(
        id=category.id,
        name=category.name,
        description=category.description,
        category_type=category.category_type,
        user_id=category.user_id,
    )


async def _delete_category(
    category_id: UUID, user_id: UUID, session: AsyncSession
) -> None:
    """Delete a category.

    Args:
        category_id: Category ID
        user_id: User ID to verify ownership
        session: Database session

    Raises:
        HTTPException: If category not found
    """
    category_dal = CategoryDAL(session=session)
    deleted = await category_dal.delete_category(category_id, user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

