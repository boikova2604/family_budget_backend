"""Tests for goal schemas."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from routers.goal.schemas import GoalCreate, GoalUpdate


class TestGoalSchemas:
    def test_goal_create(self) -> None:
        g = GoalCreate(
            name="Car",
            target_amount="1000000",
            target_date=date(2027, 6, 1),
            current_amount="0",
            priority=1,
        )
        assert g.target_amount == Decimal("1000000")

    def test_goal_update_empty_fields(self) -> None:
        u = GoalUpdate()
        assert u.model_dump(exclude_unset=True) == {}

    def test_goal_create_negative_target(self) -> None:
        with pytest.raises(ValidationError):
            GoalCreate(
                name="X",
                target_amount=Decimal("-1"),
                target_date=date(2026, 1, 1),
            )
