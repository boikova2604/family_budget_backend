from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from routers.deposit.dal import DepositDAL
from routers.deposit.schemas import DepositCreate, DepositListResponse, DepositResponse


async def _create_deposit(
    body: DepositCreate, user_id: UUID, session: AsyncSession
) -> DepositResponse:
    dal = DepositDAL(session=session)
    deposit = await dal.create_deposit(data=body, user_id=user_id)
    return DepositResponse(
        id=deposit.id,
        name=deposit.name,
        amount=deposit.amount,
        interest_rate=deposit.interest_rate,
        start_date=deposit.start_date,
        end_date=deposit.end_date,
        user_id=deposit.user_id,
    )


async def _get_deposits(user_id: UUID, session: AsyncSession) -> DepositListResponse:
    dal = DepositDAL(session=session)
    deposits = await dal.get_deposits_by_user(user_id)
    total = await dal.count_deposits_by_user(user_id)
    return DepositListResponse(
        deposits=[
            DepositResponse(
                id=d.id,
                name=d.name,
                amount=d.amount,
                interest_rate=d.interest_rate,
                start_date=d.start_date,
                end_date=d.end_date,
                user_id=d.user_id,
            )
            for d in deposits
        ],
        total=total,
    )


async def _delete_deposit(
    deposit_id: UUID, user_id: UUID, session: AsyncSession
) -> None:
    dal = DepositDAL(session=session)
    deleted = await dal.delete_deposit(deposit_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Deposit not found"
        )
