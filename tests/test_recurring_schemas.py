"""Tests for recurring Pydantic schemas."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from routers.recurring.enums import RecurringKind
from routers.recurring.schemas import RecurringCreate, RecurringOverrideUpsert


class TestRecurringSchemas:
    def test_recurring_create_coerces_amount_string(self) -> None:
        data = RecurringCreate(
            name="Salary",
            kind=RecurringKind.INCOME,
            amount="50000.00",
        )
        assert data.amount == Decimal("50000.00")

    def test_recurring_create_invalid_day(self) -> None:
        with pytest.raises(ValidationError):
            RecurringCreate(
                name="X",
                kind=RecurringKind.EXPENSE,
                amount=Decimal("100"),
                day_of_month=32,
            )

    def test_override_amount_optional(self) -> None:
        o = RecurringOverrideUpsert(skipped=False)
        assert o.amount is None

