"""DAL tests for goals."""

from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from routers.goal.dal import GoalDAL
from routers.goal.models import Goal
from routers.goal.schemas import GoalCreate


@pytest.mark.asyncio
async def test_goal_dal_create(mock_session):
    dal = GoalDAL(mock_session)
    uid = uuid4()
    data = GoalCreate(
        name="Flat",
        target_amount=Decimal("5000000"),
        target_date=date(2030, 1, 1),
    )
    row = await dal.create(data=data, user_id=uid)
    assert isinstance(row, Goal)
    mock_session.add.assert_called_once()
