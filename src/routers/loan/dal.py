from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from routers.loan.models import Loan
from routers.loan.schemas import LoanCreate


class LoanDAL:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_loan(self, *, data: LoanCreate, user_id: UUID) -> Loan:
        loan = Loan(
            name=data.name,
            total_amount=data.total_amount,
            remaining_amount=data.remaining_amount,
            monthly_payment=data.monthly_payment,
            interest_rate=data.interest_rate,
            start_date=data.start_date,
            end_date=data.end_date,
            user_id=user_id,
        )
        self.session.add(loan)
        await self.session.flush()
        return loan

    async def get_loans_by_user(self, user_id: UUID) -> list[Loan]:
        result = await self.session.execute(
            select(Loan).where(Loan.user_id == user_id).order_by(Loan.start_date.desc())
        )
        return list(result.scalars().all())

    async def get_loan_by_id(self, loan_id: UUID, user_id: UUID) -> Loan | None:
        result = await self.session.execute(
            select(Loan).where(Loan.id == loan_id, Loan.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def delete_loan(self, loan_id: UUID, user_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Loan).where(Loan.id == loan_id, Loan.user_id == user_id)
        )
        return result.rowcount > 0

    async def count_loans_by_user(self, user_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count(Loan.id)).where(Loan.user_id == user_id)
        )
        return result.scalar_one() or 0
