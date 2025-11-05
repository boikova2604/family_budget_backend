from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from .models import User


class UserDAL:
    """Data Access Layer for User entity."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_user(
        self,
        *,
        email: str,
        password: str,
        name: str | None = None,
        second_name: str | None = None,
        phone_number: str | None = None,
        is_verify: bool = False,
    ) -> User:
        """Create a new user.

        Returns the newly created persistent User instance (id available after flush).
        """
        user = User(
            email=email,
            password=password,
            name=name,
            second_name=second_name,
            phone_number=phone_number,
            is_verify=is_verify,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def update_user_password(
        self, *, email: str, new_password_hash: str
    ) -> User | None:
        result = await self.session.execute(
            update(User)
            .where(User.email == email)
            .values(password=new_password_hash)
            .returning(User)
        )
        return result.scalar_one_or_none()
