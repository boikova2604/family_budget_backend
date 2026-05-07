"""DAL for goals."""

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from routers.goal.models import Goal
from routers.goal.schemas import GoalCreate, GoalUpdate


class GoalDAL:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, data: GoalCreate, user_id: UUID) -> Goal:
        row = Goal(
            user_id=user_id,
            name=data.name,
            target_amount=data.target_amount,
            target_date=data.target_date,
            current_amount=data.current_amount,
            priority=data.priority,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def list_by_user(self, user_id: UUID) -> list[Goal]:
        result = await self.session.execute(
            select(Goal)
            .where(Goal.user_id == user_id)
            .order_by(Goal.priority.asc(), Goal.target_date.asc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, goal_id: UUID, user_id: UUID) -> Goal | None:
        result = await self.session.execute(
            select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def update(
        self, goal_id: UUID, user_id: UUID, data: GoalUpdate
    ) -> Goal | None:
        row = await self.get_by_id(goal_id, user_id)
        if not row:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(row, k, v)
        await self.session.flush()
        return row

    async def delete(self, goal_id: UUID, user_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
        )
        return result.rowcount > 0

    async def count_by_user(self, user_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count(Goal.id)).where(Goal.user_id == user_id)
        )
        return result.scalar_one() or 0
