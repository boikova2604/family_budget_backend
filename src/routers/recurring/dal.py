"""DAL for recurring entries and overrides."""

from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from routers.recurring.models import RecurringEntry, RecurringOverride
from routers.recurring.schemas import RecurringCreate, RecurringUpdate


class RecurringDAL:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, data: RecurringCreate, user_id: UUID) -> RecurringEntry:
        row = RecurringEntry(
            user_id=user_id,
            name=data.name,
            kind=data.kind,
            amount=data.amount,
            category_id=data.category_id,
            day_of_month=data.day_of_month,
            active=data.active,
            start_month=data.start_month,
            end_month=data.end_month,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def list_by_user(self, user_id: UUID) -> list[RecurringEntry]:
        result = await self.session.execute(
            select(RecurringEntry)
            .where(RecurringEntry.user_id == user_id)
            .order_by(RecurringEntry.name.asc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, entry_id: UUID, user_id: UUID) -> RecurringEntry | None:
        result = await self.session.execute(
            select(RecurringEntry).where(
                RecurringEntry.id == entry_id,
                RecurringEntry.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def update(
        self, entry_id: UUID, user_id: UUID, data: RecurringUpdate
    ) -> RecurringEntry | None:
        row = await self.get_by_id(entry_id, user_id)
        if not row:
            return None
        updates = data.model_dump(exclude_unset=True)
        for k, v in updates.items():
            setattr(row, k, v)
        await self.session.flush()
        return row

    async def delete(self, entry_id: UUID, user_id: UUID) -> bool:
        result = await self.session.execute(
            delete(RecurringEntry).where(
                RecurringEntry.id == entry_id,
                RecurringEntry.user_id == user_id,
            )
        )
        return result.rowcount > 0

    async def count_by_user(self, user_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count(RecurringEntry.id)).where(
                RecurringEntry.user_id == user_id
            )
        )
        return result.scalar_one() or 0


class RecurringOverrideDAL:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_month(
        self, recurring_id: UUID, month_first_day: date
    ) -> RecurringOverride | None:
        result = await self.session.execute(
            select(RecurringOverride).where(
                RecurringOverride.recurring_id == recurring_id,
                RecurringOverride.year_month == month_first_day,
            )
        )
        return result.scalar_one_or_none()

    async def upsert(
        self,
        *,
        recurring_id: UUID,
        month_first_day: date,
        amount: Decimal | None,
        skipped: bool,
    ) -> RecurringOverride:
        existing = await self.get_for_month(recurring_id, month_first_day)
        if existing:
            existing.amount = amount
            existing.skipped = skipped
            await self.session.flush()
            return existing
        row = RecurringOverride(
            recurring_id=recurring_id,
            year_month=month_first_day,
            amount=amount,
            skipped=skipped,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def delete_for_month(
        self, recurring_id: UUID, month_first_day: date
    ) -> bool:
        result = await self.session.execute(
            delete(RecurringOverride).where(
                RecurringOverride.recurring_id == recurring_id,
                RecurringOverride.year_month == month_first_day,
            )
        )
        return result.rowcount > 0
