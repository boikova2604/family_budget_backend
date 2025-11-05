"""Data Access Layer for Category entity."""

from uuid import UUID

from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from routers.category.enums import CategoryType
from routers.category.models import Category


class CategoryDAL:
    """Data Access Layer for Category entity."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_category(
        self,
        *,
        name: str,
        category_type: CategoryType,
        user_id: UUID,
        description: str | None = None,
    ) -> Category:
        """Create a new category.

        Args:
            name: Category name
            category_type: Type of category (income or expense)
            user_id: ID of the user who owns the category
            description: Optional category description

        Returns:
            The newly created Category instance
        """
        category = Category(
            name=name,
            category_type=category_type,
            user_id=user_id,
            description=description,
        )
        self.session.add(category)
        await self.session.flush()
        return category

    async def get_category_by_id(
        self, category_id: UUID, user_id: UUID
    ) -> Category | None:
        """Get category by ID, ensuring it belongs to the user.

        Args:
            category_id: Category ID
            user_id: User ID to verify ownership

        Returns:
            Category if found and belongs to user, None otherwise
        """
        result = await self.session.execute(
            select(Category).where(
                Category.id == category_id, Category.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_category_by_name(
        self, name: str, user_id: UUID, category_type: CategoryType | None = None
    ) -> Category | None:
        """Get category by name for a user, optionally filtered by type.

        Args:
            name: Category name
            user_id: User ID
            category_type: Optional category type filter

        Returns:
            Category if found, None otherwise
        """
        query = select(Category).where(
            Category.name == name, Category.user_id == user_id
        )
        if category_type:
            query = query.where(Category.category_type == category_type)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_categories_by_user(
        self, user_id: UUID, category_type: CategoryType | None = None
    ) -> list[Category]:
        """Get all categories for a user, optionally filtered by type.

        Args:
            user_id: User ID
            category_type: Optional category type filter

        Returns:
            List of categories
        """
        query = select(Category).where(Category.user_id == user_id)
        if category_type:
            query = query.where(Category.category_type == category_type)
        query = query.order_by(Category.name)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_category(
        self,
        *,
        category_id: UUID,
        user_id: UUID,
        name: str | None = None,
        description: str | None = None,
        category_type: CategoryType | None = None,
    ) -> Category | None:
        """Update a category.

        Args:
            category_id: Category ID
            user_id: User ID to verify ownership
            name: Optional new name
            description: Optional new description
            category_type: Optional new category type

        Returns:
            Updated Category if found, None otherwise
        """
        update_values = {}
        if name is not None:
            update_values["name"] = name
        if description is not None:
            update_values["description"] = description
        if category_type is not None:
            update_values["category_type"] = category_type

        if not update_values:
            # No changes to apply
            return await self.get_category_by_id(category_id, user_id)

        result = await self.session.execute(
            update(Category)
            .where(Category.id == category_id, Category.user_id == user_id)
            .values(**update_values)
            .returning(Category)
        )
        return result.scalar_one_or_none()

    async def delete_category(self, category_id: UUID, user_id: UUID) -> bool:
        """Delete a category.

        Args:
            category_id: Category ID
            user_id: User ID to verify ownership

        Returns:
            True if category was deleted, False if not found
        """
        result = await self.session.execute(
            delete(Category).where(
                Category.id == category_id, Category.user_id == user_id
            )
        )
        return result.rowcount > 0

    async def count_categories_by_user(
        self, user_id: UUID, category_type: CategoryType | None = None
    ) -> int:
        """Count categories for a user.

        Args:
            user_id: User ID
            category_type: Optional category type filter

        Returns:
            Number of categories
        """
        query = select(func.count(Category.id)).where(Category.user_id == user_id)
        if category_type:
            query = query.where(Category.category_type == category_type)
        result = await self.session.execute(query)
        return result.scalar_one() or 0

