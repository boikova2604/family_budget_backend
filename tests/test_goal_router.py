"""Router tests for goals."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.goal.schemas import GoalDiagnosticsResponse, GoalListResponse, GoalResponse


class TestGoalRouter:
    @pytest.fixture
    def mock_user_id(self):
        return str(uuid4())

    @pytest.mark.asyncio
    async def test_diagnostics(self, client, mock_user_id):
        mock_diag = GoalDiagnosticsResponse(
            lookback_months=3,
            available_per_month=Decimal("10000"),
            total_required_monthly=Decimal("5000"),
            affordable_goal_ids=[],
            goals=[],
            warning=None,
        )
        with patch(
            "routers.goal.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.goal.router._goal_diagnostics",
                new_callable=AsyncMock,
                return_value=mock_diag,
            ):
                r = client.get(
                    "/api/goal/diagnostics?lookback_months=3",
                    cookies={"access_token": "t"},
                )
                assert r.status_code == status.HTTP_200_OK
                assert r.json()["lookback_months"] == 3

    @pytest.mark.asyncio
    async def test_list_goals(self, client, mock_user_id):
        mock_list = GoalListResponse(goals=[], total=0)
        with patch(
            "routers.goal.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.goal.router._list_goals",
                new_callable=AsyncMock,
                return_value=mock_list,
            ):
                r = client.get("/api/goal/", cookies={"access_token": "t"})
                assert r.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_create_goal(self, client, mock_user_id):
        gid = uuid4()
        uid = uuid4()
        resp = GoalResponse(
            id=gid,
            name="Car",
            target_amount=Decimal("1000000"),
            target_date=date(2027, 1, 1),
            current_amount=Decimal("0"),
            priority=0,
            user_id=uid,
        )
        with patch(
            "routers.goal.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.goal.router._create_goal",
                new_callable=AsyncMock,
                return_value=resp,
            ):
                r = client.post(
                    "/api/goal/",
                    json={
                        "name": "Car",
                        "target_amount": "1000000",
                        "target_date": "2027-01-01",
                    },
                    cookies={"access_token": "t"},
                )
                assert r.status_code == status.HTTP_201_CREATED
