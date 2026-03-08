from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from pydantic_config import default_config


class LoanCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    total_amount: Decimal = Field(..., gt=0)
    remaining_amount: Decimal = Field(..., ge=0)
    monthly_payment: Decimal = Field(..., gt=0)
    interest_rate: Decimal = Field(..., ge=0)
    start_date: date
    end_date: date | None = None

    @field_validator("total_amount", "remaining_amount", "monthly_payment", "interest_rate", mode="before")
    @classmethod
    def coerce_decimal(cls, v: object) -> Decimal:
        if isinstance(v, str):
            return Decimal(v)
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return v  # type: ignore[return-value]

    model_config = default_config()


class LoanResponse(BaseModel):
    id: UUID
    name: str
    total_amount: Decimal
    remaining_amount: Decimal
    monthly_payment: Decimal
    interest_rate: Decimal
    start_date: date
    end_date: date | None
    user_id: UUID

    model_config = default_config()


class LoanListResponse(BaseModel):
    loans: list[LoanResponse]
    total: int

    model_config = default_config()
