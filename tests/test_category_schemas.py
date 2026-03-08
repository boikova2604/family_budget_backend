"""Tests for Category schemas."""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from routers.category.enums import CategoryType
from routers.category.schemas import (
    CategoryCreate,
    CategoryListResponse,
    CategoryResponse,
    CategoryUpdate,
)


class TestCategoryCreate:
    """Test cases for CategoryCreate schema."""

    def test_valid_create(self):
        data = CategoryCreate(
            name="Food",
            category_type=CategoryType.EXPENSE,
            description="Food expenses",
        )
        assert data.name == "Food"
        assert data.category_type == CategoryType.EXPENSE.value
        assert data.description == "Food expenses"

    def test_create_without_description(self):
        data = CategoryCreate(name="Salary", category_type=CategoryType.INCOME)
        assert data.name == "Salary"
        assert data.description is None

    def test_create_strips_whitespace(self):
        data = CategoryCreate(name="  Food  ", category_type=CategoryType.EXPENSE)
        assert data.name == "Food"

    def test_create_empty_name_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(name="", category_type=CategoryType.EXPENSE)

    def test_create_name_too_long_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(name="x" * 101, category_type=CategoryType.EXPENSE)

    def test_create_description_too_long_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(
                name="Food",
                category_type=CategoryType.EXPENSE,
                description="x" * 256,
            )

    def test_create_missing_name_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(category_type=CategoryType.EXPENSE)

    def test_create_missing_category_type_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(name="Food")

    def test_create_invalid_category_type_fails(self):
        with pytest.raises(ValidationError):
            CategoryCreate(name="Food", category_type="invalid")

    def test_create_from_string_type(self):
        data = CategoryCreate(name="Food", category_type="expense")
        assert data.category_type == "expense"


class TestCategoryUpdate:
    """Test cases for CategoryUpdate schema."""

    def test_update_name_only(self):
        data = CategoryUpdate(name="New Name")
        assert data.name == "New Name"
        assert data.description is None
        assert data.category_type is None

    def test_update_all_fields(self):
        data = CategoryUpdate(
            name="Updated",
            description="Updated desc",
            category_type=CategoryType.INCOME,
        )
        assert data.name == "Updated"
        assert data.description == "Updated desc"

    def test_update_empty_body(self):
        data = CategoryUpdate()
        assert data.name is None
        assert data.description is None
        assert data.category_type is None

    def test_update_name_too_long_fails(self):
        with pytest.raises(ValidationError):
            CategoryUpdate(name="x" * 101)


class TestCategoryResponse:
    """Test cases for CategoryResponse schema."""

    def test_valid_response(self):
        cat_id = uuid4()
        user_id = uuid4()
        data = CategoryResponse(
            id=cat_id,
            name="Food",
            description=None,
            category_type=CategoryType.EXPENSE,
            user_id=user_id,
        )
        assert data.id == cat_id
        assert data.name == "Food"
        assert data.user_id == user_id


class TestCategoryListResponse:
    """Test cases for CategoryListResponse schema."""

    def test_empty_list(self):
        data = CategoryListResponse(categories=[], total=0)
        assert data.categories == []
        assert data.total == 0

    def test_with_categories(self):
        cat = CategoryResponse(
            id=uuid4(),
            name="Food",
            description=None,
            category_type=CategoryType.EXPENSE,
            user_id=uuid4(),
        )
        data = CategoryListResponse(categories=[cat], total=1)
        assert len(data.categories) == 1
        assert data.total == 1
