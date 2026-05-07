"""DAL tests for recurring."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from routers.recurring.dal import RecurringDAL, RecurringOverrideDAL
from routers.recurring.enums import RecurringKind
from routers.recurring.models import RecurringEntry
from routers.recurring.schemas import RecurringCreate


@pytest.mark.asyncio
async def test_recurring_dal_create(mock_session):
    dal = RecurringDAL(mock_session)
    uid = uuid4()
    data = RecurringCreate(
        name="Salary",
        kind=RecurringKind.INCOME,
        amount=Decimal("100"),
    )
    row = await dal.create(data=data, user_id=uid)
    assert isinstance(row, RecurringEntry)
    mock_session.add.assert_called_once()
    mock_session.flush.assert_called_once()


@pytest.mark.asyncio
async def test_override_dal_upsert_updates_existing(mock_session):
    dal = RecurringOverrideDAL(mock_session)
    rid = uuid4()
    ym = date(2026, 3, 1)
    existing = MagicMock()
    existing.amount = Decimal("50")
    existing.skipped = False

    res = MagicMock()
    res.scalar_one_or_none.return_value = existing
    mock_session.execute = AsyncMock(return_value=res)

    result = await dal.upsert(
        recurring_id=rid,
        month_first_day=ym,
        amount=Decimal("99"),
        skipped=False,
    )
    assert result is existing
    assert existing.amount == Decimal("99")
    mock_session.flush.assert_called_once()
