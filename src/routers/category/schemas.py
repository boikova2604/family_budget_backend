"""Pydantic schemas for Category operations."""

from uuid import UUID

from pydantic import BaseModel, Field

from pydantic_config import default_config
from routers.category.enums import CategoryType


# Request schemas
class CategoryCreate(BaseModel):
    """Schema for creating a new category."""

    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: str | None = Field(
        None, max_length=255, description="Category description"
    )
    category_type: CategoryType = Field(
        ..., description="Category type (income or expense)"
    )

    model_config = default_config()


class CategoryUpdate(BaseModel):
    """Schema for updating a category."""

    name: str | None = Field(
        None, min_length=1, max_length=100, description="Category name"
    )
    description: str | None = Field(
        None, max_length=255, description="Category description"
    )
    category_type: CategoryType | None = Field(None, description="Category type")

    model_config = default_config()


# Response schemas
class CategoryResponse(BaseModel):
    """Schema for category response."""

    id: UUID
    name: str
    description: str | None
    category_type: CategoryType
    user_id: UUID

    model_config = default_config()


class CategoryListResponse(BaseModel):
    """Schema for list of categories response."""

    categories: list[CategoryResponse]
    total: int

    model_config = default_config()
