"""Tests for recurring actions."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from routers.recurring.actions import _monthly_plan
from routers.recurring.enums import RecurringKind


@pytest.mark.asyncio
async def test_monthly_plan_override_amount(mock_session):
    uid = uuid4()
    eid = uuid4()
    entry = MagicMock()
    entry.id = eid
    entry.active = True
    entry.start_month = None
    entry.end_month = None
    entry.name = "Rent"
    entry.kind = RecurringKind.EXPENSE
    entry.amount = Decimal("30000")

    ov = MagicMock()
    ov.skipped = False
    ov.amount = Decimal("25000")

    with patch("routers.recurring.actions.RecurringDAL") as RD:
        RD.return_value.list_by_user = AsyncMock(return_value=[entry])
        with patch("routers.recurring.actions.RecurringOverrideDAL") as OD:
            OD.return_value.get_for_month = AsyncMock(return_value=ov)
            res = await _monthly_plan(uid, mock_session, date(2026, 5, 1))
    assert res.expense == Decimal("25000")
    assert res.net == Decimal("-25000")


@pytest.mark.asyncio
async def test_monthly_plan_skipped_excluded(mock_session):
    uid = uuid4()
    entry = MagicMock()
    entry.id = uuid4()
    entry.active = True
    entry.start_month = None
    entry.end_month = None
    entry.name = "Bonus"
    entry.kind = RecurringKind.INCOME
    entry.amount = Decimal("10000")

    ov = MagicMock()
    ov.skipped = True

    with patch("routers.recurring.actions.RecurringDAL") as RD:
        RD.return_value.list_by_user = AsyncMock(return_value=[entry])
        with patch("routers.recurring.actions.RecurringOverrideDAL") as OD:
            OD.return_value.get_for_month = AsyncMock(return_value=ov)
            res = await _monthly_plan(uid, mock_session, date(2026, 5, 1))
    assert res.income == Decimal("0")
