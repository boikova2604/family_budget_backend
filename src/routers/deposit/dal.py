from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from routers.deposit.models import Deposit
from routers.deposit.schemas import DepositCreate


class DepositDAL:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_deposit(self, *, data: DepositCreate, user_id: UUID) -> Deposit:
        deposit = Deposit(
            name=data.name,
            amount=data.amount,
            interest_rate=data.interest_rate,
            start_date=data.start_date,
            end_date=data.end_date,
            user_id=user_id,
        )
        self.session.add(deposit)
        await self.session.flush()
        return deposit

    async def get_deposits_by_user(self, user_id: UUID) -> list[Deposit]:
        result = await self.session.execute(
            select(Deposit)
            .where(Deposit.user_id == user_id)
            .order_by(Deposit.start_date.desc())
        )
        return list(result.scalars().all())

    async def get_deposit_by_id(
        self, deposit_id: UUID, user_id: UUID
    ) -> Deposit | None:
        result = await self.session.execute(
            select(Deposit).where(Deposit.id == deposit_id, Deposit.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def delete_deposit(self, deposit_id: UUID, user_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Deposit).where(
                Deposit.id == deposit_id, Deposit.user_id == user_id
            )
        )
        return result.rowcount > 0

    async def count_deposits_by_user(self, user_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count(Deposit.id)).where(Deposit.user_id == user_id)
        )
        return result.scalar_one() or 0
