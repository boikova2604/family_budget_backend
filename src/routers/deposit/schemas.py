from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from pydantic_config import default_config


class DepositCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    amount: Decimal = Field(..., gt=0)
    interest_rate: Decimal = Field(..., ge=0)
    start_date: date
    end_date: date | None = None

    @field_validator("amount", "interest_rate", mode="before")
    @classmethod
    def coerce_decimal(cls, v: object) -> Decimal:
        if isinstance(v, str):
            return Decimal(v)
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return v  # type: ignore[return-value]

    model_config = default_config()


class DepositResponse(BaseModel):
    id: UUID
    name: str
    amount: Decimal
    interest_rate: Decimal
    start_date: date
    end_date: date | None
    user_id: UUID

    model_config = default_config()


class DepositListResponse(BaseModel):
    deposits: list[DepositResponse]
    total: int

    model_config = default_config()
