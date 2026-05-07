"""Router tests for recurring."""

from datetime import date
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from fastapi import status

from routers.recurring.schemas import MonthlyPlanResponse, RecurringListResponse, RecurringResponse
from routers.recurring.enums import RecurringKind


class TestRecurringRouter:
    @pytest.fixture
    def mock_user_id(self):
        return str(uuid4())

    @pytest.mark.asyncio
    async def test_list_recurring(self, client, mock_user_id):
        mock_response = RecurringListResponse(entries=[], total=0)
        with patch(
            "routers.recurring.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.recurring.router._list_recurring",
                new_callable=AsyncMock,
                return_value=mock_response,
            ) as m:
                r = client.get("/api/recurring/", cookies={"access_token": "t"})
                assert r.status_code == status.HTTP_200_OK
                assert r.json()["total"] == 0
                m.assert_called_once()

    @pytest.mark.asyncio
    async def test_monthly_plan(self, client, mock_user_id):
        mock_plan = MonthlyPlanResponse(
            month=date(2026, 5, 1),
            income=Decimal("0"),
            expense=Decimal("0"),
            net=Decimal("0"),
            entries=[],
        )
        with patch(
            "routers.recurring.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.recurring.router._monthly_plan",
                new_callable=AsyncMock,
                return_value=mock_plan,
            ):
                r = client.get(
                    "/api/recurring/monthly-plan?month=2026-05",
                    cookies={"access_token": "t"},
                )
                assert r.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_create_recurring(self, client, mock_user_id):
        gid = uuid4()
        uid = uuid4()
        resp = RecurringResponse(
            id=gid,
            name="Salary",
            kind=RecurringKind.INCOME,
            amount=Decimal("50000"),
            category_id=None,
            day_of_month=1,
            active=True,
            start_month=None,
            end_month=None,
            user_id=uid,
        )
        with patch(
            "routers.recurring.router.get_current_user",
            new_callable=AsyncMock,
            return_value=mock_user_id,
        ):
            with patch(
                "routers.recurring.router._create_recurring",
                new_callable=AsyncMock,
                return_value=resp,
            ):
                r = client.post(
                    "/api/recurring/",
                    json={
                        "name": "Salary",
                        "kind": "income",
                        "amount": "50000",
                    },
                    cookies={"access_token": "t"},
                )
                assert r.status_code == status.HTTP_201_CREATED
