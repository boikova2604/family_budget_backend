"""Pydantic schemas for recurring entries."""

from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from pydantic_config import default_config
from routers.recurring.enums import RecurringKind


def _coerce_decimal(v: object) -> Decimal:
    if isinstance(v, str):
        return Decimal(v)
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    return v  # type: ignore[return-value]


class RecurringCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    kind: RecurringKind
    amount: Decimal = Field(..., gt=0)
    category_id: UUID | None = None
    day_of_month: int | None = Field(None, ge=1, le=31)
    active: bool = True
    start_month: date | None = None
    end_month: date | None = None

    @field_validator("amount", mode="before")
    @classmethod
    def coerce_amount(cls, v: object) -> Decimal:
        return _coerce_decimal(v)

    model_config = default_config()


class RecurringUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    kind: RecurringKind | None = None
    amount: Decimal | None = Field(None, gt=0)
    category_id: UUID | None = None
    day_of_month: int | None = Field(None, ge=1, le=31)
    active: bool | None = None
    start_month: date | None = None
    end_month: date | None = None

    @field_validator("amount", mode="before")
    @classmethod
    def coerce_amount(cls, v: object) -> Decimal | None:
        if v is None:
            return None
        return _coerce_decimal(v)

    model_config = default_config()


class RecurringResponse(BaseModel):
    id: UUID
    name: str
    kind: RecurringKind
    amount: Decimal
    category_id: UUID | None
    day_of_month: int | None
    active: bool
    start_month: date | None
    end_month: date | None
    user_id: UUID

    model_config = default_config()


class RecurringListResponse(BaseModel):
    entries: list[RecurringResponse]
    total: int

    model_config = default_config()


class RecurringOverrideUpsert(BaseModel):
    """Upsert body: skipped=true excludes line from plan; amount overrides template."""

    skipped: bool = False
    amount: Decimal | None = Field(None, gt=0)

    @field_validator("amount", mode="before")
    @classmethod
    def coerce_amount(cls, v: object) -> Decimal | None:
        if v is None:
            return None
        return _coerce_decimal(v)

    model_config = default_config()


class ResolvedRecurringEntry(BaseModel):
    recurring_id: UUID
    name: str
    kind: RecurringKind
    template_amount: Decimal
    effective_amount: Decimal
    from_override: bool
    skipped: bool

    model_config = default_config()


class MonthlyPlanResponse(BaseModel):
    month: date
    income: Decimal
    expense: Decimal
    net: Decimal
    entries: list[ResolvedRecurringEntry]

    model_config = default_config()
