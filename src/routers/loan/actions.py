from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from routers.loan.dal import LoanDAL
from routers.loan.schemas import LoanCreate, LoanListResponse, LoanResponse


async def _create_loan(
    body: LoanCreate, user_id: UUID, session: AsyncSession
) -> LoanResponse:
    dal = LoanDAL(session=session)
    loan = await dal.create_loan(data=body, user_id=user_id)
    return LoanResponse(
        id=loan.id,
        name=loan.name,
        total_amount=loan.total_amount,
        remaining_amount=loan.remaining_amount,
        monthly_payment=loan.monthly_payment,
        interest_rate=loan.interest_rate,
        start_date=loan.start_date,
        end_date=loan.end_date,
        user_id=loan.user_id,
    )


async def _get_loans(user_id: UUID, session: AsyncSession) -> LoanListResponse:
    dal = LoanDAL(session=session)
    loans = await dal.get_loans_by_user(user_id)
    total = await dal.count_loans_by_user(user_id)
    return LoanListResponse(
        loans=[
            LoanResponse(
                id=l.id,
                name=l.name,
                total_amount=l.total_amount,
                remaining_amount=l.remaining_amount,
                monthly_payment=l.monthly_payment,
                interest_rate=l.interest_rate,
                start_date=l.start_date,
                end_date=l.end_date,
                user_id=l.user_id,
            )
            for l in loans
        ],
        total=total,
    )


async def _delete_loan(
    loan_id: UUID, user_id: UUID, session: AsyncSession
) -> None:
    dal = LoanDAL(session=session)
    deleted = await dal.delete_loan(loan_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found"
        )
