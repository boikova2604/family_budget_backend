"""Goal CRUD and feasibility diagnostics."""

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from routers.goal.dal import GoalDAL
from routers.goal.models import Goal
from routers.goal.schemas import (
    GoalCreate,
    GoalDiagnosticsResponse,
    GoalDiagnosticsRow,
    GoalListResponse,
    GoalResponse,
    GoalUpdate,
)
from routers.loan.dal import LoanDAL
from routers.transaction.dal import TransactionDAL


def subtract_calendar_months_first(d: date, months: int) -> date:
    y, m = d.year, d.month
    m -= months
    while m <= 0:
        m += 12
        y -= 1
    return date(y, m, 1)


def completed_months_window(
    today: date, lookback_months: int
) -> tuple[datetime, datetime]:
    """Inclusive UTC range covering the last `lookback_months` completed calendar months."""
    first_this = date(today.year, today.month, 1)
    period_end_day = first_this - timedelta(days=1)
    period_start = subtract_calendar_months_first(
        date(period_end_day.year, period_end_day.month, 1),
        lookback_months - 1,
    )
    start_dt = datetime.combine(period_start, time.min, tzinfo=UTC)
    end_dt = datetime.combine(
        period_end_day, time(23, 59, 59, 999999), tzinfo=UTC
    )
    return start_dt, end_dt


def months_remaining_to_target(today: date, target: date) -> int:
    if target <= today:
        return 0
    months = (target.year - today.year) * 12 + (target.month - today.month)
    if target.day < today.day:
        months -= 1
    return max(months, 1)


def progress_percent(current: Decimal, target: Decimal) -> Decimal:
    if target <= 0:
        return Decimal("0")
    pct = (current / target) * Decimal("100")
    if pct > 100:
        return Decimal("100")
    return pct.quantize(Decimal("0.01"))


def _to_goal_response(row: Goal) -> GoalResponse:
    return GoalResponse(
        id=row.id,
        name=row.name,
        target_amount=row.target_amount,
        target_date=row.target_date,
        current_amount=row.current_amount,
        priority=row.priority,
        user_id=row.user_id,
    )


def _compute_required_monthly(goal: Goal, today: date) -> tuple[int, Decimal]:
    remaining = goal.target_amount - goal.current_amount
    if remaining <= 0:
        return 0, Decimal("0")
    if goal.target_date < today:
        return 0, remaining
    months_left = months_remaining_to_target(today, goal.target_date)
    return months_left, (remaining / Decimal(months_left)).quantize(Decimal("0.01"))


async def _create_goal(
    body: GoalCreate, user_id: UUID, session: AsyncSession
) -> GoalResponse:
    dal = GoalDAL(session)
    row = await dal.create(data=body, user_id=user_id)
    return _to_goal_response(row)


async def _list_goals(user_id: UUID, session: AsyncSession) -> GoalListResponse:
    dal = GoalDAL(session)
    rows = await dal.list_by_user(user_id)
    total = await dal.count_by_user(user_id)
    return GoalListResponse(goals=[_to_goal_response(g) for g in rows], total=total)


async def _get_goal(
    goal_id: UUID, user_id: UUID, session: AsyncSession
) -> GoalResponse:
    dal = GoalDAL(session)
    row = await dal.get_by_id(goal_id, user_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return _to_goal_response(row)


async def _update_goal(
    goal_id: UUID, body: GoalUpdate, user_id: UUID, session: AsyncSession
) -> GoalResponse:
    dal = GoalDAL(session)
    row = await dal.update(goal_id, user_id, body)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return _to_goal_response(row)


async def _delete_goal(goal_id: UUID, user_id: UUID, session: AsyncSession) -> None:
    dal = GoalDAL(session)
    if not await dal.delete(goal_id, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")


async def _goal_diagnostics(
    user_id: UUID,
    session: AsyncSession,
    lookback_months: int,
    today: date | None = None,
) -> GoalDiagnosticsResponse:
    today = today or date.today()
    start_dt, end_dt = completed_months_window(today, lookback_months)

    tx_dal = TransactionDAL(session=session)
    txn_count = await tx_dal.count_transactions_by_user(
        user_id=user_id,
        start_date=start_dt,
        end_date=end_dt,
    )
    warning: str | None = None
    if txn_count == 0:
        warning = "not_enough_data"

    summary = await tx_dal.get_transaction_summary(
        user_id=user_id,
        start_date=start_dt,
        end_date=end_dt,
    )
    net_total = summary["total_income"] - summary["total_expense"]
    if txn_count == 0:
        avg_net = Decimal("0")
    else:
        avg_net = (net_total / Decimal(lookback_months)).quantize(Decimal("0.01"))

    loan_dal = LoanDAL(session=session)
    loans = await loan_dal.get_loans_by_user(user_id)
    loans_outflow = sum((ln.monthly_payment for ln in loans), Decimal("0"))

    available_per_month = avg_net - loans_outflow

    goal_dal = GoalDAL(session)
    goals = await goal_dal.list_by_user(user_id)

    rows_out: list[GoalDiagnosticsRow] = []
    total_req = Decimal("0")

    # Stable greedy order: priority asc, target_date asc, id
    sorted_goals = sorted(goals, key=lambda g: (g.priority, g.target_date, str(g.id)))

    running = Decimal("0")
    affordable_ids: list[UUID] = []

    for g in sorted_goals:
        remaining = g.target_amount - g.current_amount
        mr, req_display = _compute_required_monthly(g, today)

        if remaining <= 0:
            feasible = True
            shortfall = Decimal("0")
        elif g.target_date < today:
            feasible = False
            shortfall = remaining
        else:
            feasible = (
                req_display <= available_per_month if txn_count > 0 else False
            )
            shortfall = (
                (req_display - available_per_month)
                if req_display > available_per_month
                else Decimal("0")
            ).quantize(Decimal("0.01"))

        total_req += req_display

        rows_out.append(
            GoalDiagnosticsRow(
                goal_id=g.id,
                name=g.name,
                months_remaining=mr,
                required_monthly=req_display,
                feasible=feasible,
                shortfall=shortfall,
                progress_percent=progress_percent(g.current_amount, g.target_amount),
            )
        )

        if remaining > 0 and txn_count > 0 and req_display > 0:
            if running + req_display <= available_per_month + Decimal("0.0001"):
                affordable_ids.append(g.id)
                running += req_display

    return GoalDiagnosticsResponse(
        lookback_months=lookback_months,
        available_per_month=available_per_month.quantize(Decimal("0.01")),
        total_required_monthly=total_req.quantize(Decimal("0.01")),
        affordable_goal_ids=affordable_ids,
        goals=rows_out,
        warning=warning,
    )
