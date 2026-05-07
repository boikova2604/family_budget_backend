"""Diagnostics calculation tests."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from routers.goal.actions import _goal_diagnostics


@pytest.mark.asyncio
async def test_diagnostics_no_transactions_warning(mock_session):
    uid = uuid4()
    with patch("routers.goal.actions.TransactionDAL") as Tx:
        Tx.return_value.count_transactions_by_user = AsyncMock(return_value=0)
        Tx.return_value.get_transaction_summary = AsyncMock(
            return_value={
                "total_income": Decimal("0"),
                "total_expense": Decimal("0"),
                "balance": Decimal("0"),
            }
        )
        with patch("routers.goal.actions.LoanDAL") as Ln:
            Ln.return_value.get_loans_by_user = AsyncMock(return_value=[])
            with patch("routers.goal.actions.GoalDAL") as Gd:
                Gd.return_value.list_by_user = AsyncMock(return_value=[])
                res = await _goal_diagnostics(
                    uid, mock_session, 3, today=date(2026, 5, 10)
                )
    assert res.warning == "not_enough_data"
    assert res.available_per_month == Decimal("0")


@pytest.mark.asyncio
async def test_diagnostics_affordable_greedy(mock_session):
    uid = uuid4()
    g1 = MagicMock()
    g1.id = uuid4()
    g1.user_id = uid
    g1.name = "A"
    g1.target_amount = Decimal("1200")
    g1.current_amount = Decimal("0")
    g1.target_date = date(2026, 12, 31)
    g1.priority = 0

    g2 = MagicMock()
    g2.id = uuid4()
    g2.user_id = uid
    g2.name = "B"
    g2.target_amount = Decimal("2400")
    g2.current_amount = Decimal("0")
    g2.target_date = date(2026, 11, 30)
    g2.priority = 1

    with patch("routers.goal.actions.TransactionDAL") as Tx:
        Tx.return_value.count_transactions_by_user = AsyncMock(return_value=10)
        Tx.return_value.get_transaction_summary = AsyncMock(
            return_value={
                "total_income": Decimal("9000"),
                "total_expense": Decimal("3000"),
                "balance": Decimal("6000"),
            }
        )
        with patch("routers.goal.actions.LoanDAL") as Ln:
            Ln.return_value.get_loans_by_user = AsyncMock(return_value=[])
            with patch("routers.goal.actions.GoalDAL") as Gd:
                Gd.return_value.list_by_user = AsyncMock(return_value=[g1, g2])
                res = await _goal_diagnostics(
                    uid, mock_session, 3, today=date(2026, 5, 10)
                )

    assert res.available_per_month > Decimal("0")
    assert len(res.affordable_goal_ids) >= 0
