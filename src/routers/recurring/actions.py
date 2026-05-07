"""Business logic for recurring budget entries."""

import re
from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from routers.category.dal import CategoryDAL
from routers.recurring.dal import RecurringDAL, RecurringOverrideDAL
from routers.recurring.enums import RecurringKind
from routers.recurring.schemas import (
    MonthlyPlanResponse,
    RecurringCreate,
    RecurringListResponse,
    RecurringOverrideUpsert,
    RecurringResponse,
    RecurringUpdate,
    ResolvedRecurringEntry,
)


def normalize_month_first(d: date) -> date:
    return date(d.year, d.month, 1)


_YEAR_MONTH_RE = re.compile(r"^(\d{4})-(\d{1,2})$")


def parse_year_month_param(value: str) -> date:
    m = _YEAR_MONTH_RE.match(value.strip())
    if not m:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="month must be YYYY-MM",
        )
    y, mo = int(m.group(1)), int(m.group(2))
    if mo < 1 or mo > 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid month",
        )
    return date(y, mo, 1)


async def _ensure_category(
    session: AsyncSession, user_id: UUID, category_id: UUID | None
) -> None:
    if category_id is None:
        return
    cat_dal = CategoryDAL(session=session)
    cat = await cat_dal.get_category_by_id(category_id, user_id)
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )


def _to_response(row: object) -> RecurringResponse:
    return RecurringResponse(
        id=row.id,
        name=row.name,
        kind=row.kind,
        amount=row.amount,
        category_id=row.category_id,
        day_of_month=row.day_of_month,
        active=row.active,
        start_month=row.start_month,
        end_month=row.end_month,
        user_id=row.user_id,
    )


def _applies_to_month(entry: object, month_first: date) -> bool:
    if not entry.active:
        return False
    if entry.start_month is not None:
        sm = normalize_month_first(entry.start_month)
        if month_first < sm:
            return False
    if entry.end_month is not None:
        em = normalize_month_first(entry.end_month)
        if month_first > em:
            return False
    return True


async def _create_recurring(
    body: RecurringCreate, user_id: UUID, session: AsyncSession
) -> RecurringResponse:
    await _ensure_category(session, user_id, body.category_id)
    patch_dates: dict[str, date] = {}
    if body.start_month is not None:
        patch_dates["start_month"] = normalize_month_first(body.start_month)
    if body.end_month is not None:
        patch_dates["end_month"] = normalize_month_first(body.end_month)
    data = body.model_copy(update=patch_dates)
    dal = RecurringDAL(session)
    row = await dal.create(data=data, user_id=user_id)
    return _to_response(row)


async def _list_recurring(user_id: UUID, session: AsyncSession) -> RecurringListResponse:
    dal = RecurringDAL(session)
    rows = await dal.list_by_user(user_id)
    total = await dal.count_by_user(user_id)
    return RecurringListResponse(entries=[_to_response(r) for r in rows], total=total)


async def _get_recurring(
    entry_id: UUID, user_id: UUID, session: AsyncSession
) -> RecurringResponse:
    dal = RecurringDAL(session)
    row = await dal.get_by_id(entry_id, user_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return _to_response(row)


async def _update_recurring(
    entry_id: UUID, body: RecurringUpdate, user_id: UUID, session: AsyncSession
) -> RecurringResponse:
    await _ensure_category(session, user_id, body.category_id)
    patch = body.model_dump(exclude_unset=True)
    if "start_month" in patch and patch["start_month"] is not None:
        patch["start_month"] = normalize_month_first(patch["start_month"])
    if "end_month" in patch and patch["end_month"] is not None:
        patch["end_month"] = normalize_month_first(patch["end_month"])
    body_norm = RecurringUpdate(**patch)
    dal = RecurringDAL(session)
    row = await dal.update(entry_id, user_id, body_norm)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return _to_response(row)


async def _delete_recurring(entry_id: UUID, user_id: UUID, session: AsyncSession) -> None:
    dal = RecurringDAL(session)
    if not await dal.delete(entry_id, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")


async def _upsert_override(
    recurring_id: UUID,
    year_month_str: str,
    body: RecurringOverrideUpsert,
    user_id: UUID,
    session: AsyncSession,
) -> None:
    dal_r = RecurringDAL(session)
    entry = await dal_r.get_by_id(recurring_id, user_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    month_first = parse_year_month_param(year_month_str)
    dal_o = RecurringOverrideDAL(session)
    amount = None if body.skipped else body.amount
    try:
        await dal_o.upsert(
            recurring_id=recurring_id,
            month_first_day=month_first,
            amount=amount,
            skipped=body.skipped,
        )
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Override conflict",
        ) from None


async def _delete_override(
    recurring_id: UUID,
    year_month_str: str,
    user_id: UUID,
    session: AsyncSession,
) -> None:
    dal_r = RecurringDAL(session)
    entry = await dal_r.get_by_id(recurring_id, user_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    month_first = parse_year_month_param(year_month_str)
    dal_o = RecurringOverrideDAL(session)
    await dal_o.delete_for_month(recurring_id, month_first)


async def _monthly_plan(
    user_id: UUID,
    session: AsyncSession,
    month_first: date,
) -> MonthlyPlanResponse:
    dal_r = RecurringDAL(session)
    dal_o = RecurringOverrideDAL(session)
    rows = await dal_r.list_by_user(user_id)

    resolved: list[ResolvedRecurringEntry] = []
    total_income = Decimal("0")
    total_expense = Decimal("0")

    for entry in rows:
        if not _applies_to_month(entry, month_first):
            continue
        ov = await dal_o.get_for_month(entry.id, month_first)
        skipped = bool(ov and ov.skipped)
        from_override = ov is not None
        if skipped:
            resolved.append(
                ResolvedRecurringEntry(
                    recurring_id=entry.id,
                    name=entry.name,
                    kind=entry.kind,
                    template_amount=entry.amount,
                    effective_amount=Decimal("0"),
                    from_override=from_override,
                    skipped=True,
                )
            )
            continue
        if ov is not None and ov.amount is not None:
            effective = ov.amount
            from_ov = True
        else:
            effective = entry.amount
            from_ov = bool(ov is not None)
        if entry.kind == RecurringKind.INCOME:
            total_income += effective
        else:
            total_expense += effective
        resolved.append(
            ResolvedRecurringEntry(
                recurring_id=entry.id,
                name=entry.name,
                kind=entry.kind,
                template_amount=entry.amount,
                effective_amount=effective,
                from_override=from_ov,
                skipped=False,
            )
        )

    return MonthlyPlanResponse(
        month=month_first,
        income=total_income,
        expense=total_expense,
        net=total_income - total_expense,
        entries=resolved,
    )
