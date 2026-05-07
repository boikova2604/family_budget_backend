"""Schemas for goals and feasibility diagnostics."""

from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from pydantic_config import default_config


def _coerce_decimal(v: object) -> Decimal:
    if isinstance(v, str):
        return Decimal(v)
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    return v  # type: ignore[return-value]


class GoalCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    target_amount: Decimal = Field(..., gt=0)
    target_date: date
    current_amount: Decimal = Field(default=Decimal("0"), ge=0)
    priority: int = 0

    @field_validator("target_amount", "current_amount", mode="before")
    @classmethod
    def coerce_dec(cls, v: object) -> Decimal:
        return _coerce_decimal(v)

    model_config = default_config()


class GoalUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    target_amount: Decimal | None = Field(None, gt=0)
    target_date: date | None = None
    current_amount: Decimal | None = Field(None, ge=0)
    priority: int | None = None

    @field_validator("target_amount", "current_amount", mode="before")
    @classmethod
    def coerce_dec(cls, v: object) -> Decimal | None:
        if v is None:
            return None
        return _coerce_decimal(v)

    model_config = default_config()


class GoalResponse(BaseModel):
    id: UUID
    name: str
    target_amount: Decimal
    target_date: date
    current_amount: Decimal
    priority: int
    user_id: UUID

    model_config = default_config()


class GoalListResponse(BaseModel):
    goals: list[GoalResponse]
    total: int

    model_config = default_config()


class GoalDiagnosticsRow(BaseModel):
    goal_id: UUID
    name: str
    months_remaining: int
    required_monthly: Decimal
    feasible: bool
    shortfall: Decimal
    progress_percent: Decimal

    model_config = default_config()


class GoalDiagnosticsResponse(BaseModel):
    lookback_months: int
    available_per_month: Decimal
    total_required_monthly: Decimal
    affordable_goal_ids: list[UUID]
    goals: list[GoalDiagnosticsRow]
    warning: str | None

    model_config = default_config()
