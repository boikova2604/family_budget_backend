"""Pydantic schemas for Transaction operations."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from pydantic_config import default_config


# Request schemas
class TransactionCreate(BaseModel):
    """Schema for creating a new transaction."""

    amount: Decimal = Field(
        ..., gt=0, description="Transaction amount (must be positive)"
    )
    description: str | None = Field(None, description="Transaction description")
    category_id: str = Field(..., description="Category ID (UUID) or category name")
    transaction_date: datetime | None = Field(
        None, description="Transaction date (defaults to now)"
    )

    @field_validator("amount", mode="before")
    @classmethod
    def coerce_amount(cls, v: object) -> Decimal:
        if isinstance(v, str):
            return Decimal(v)
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return v  # type: ignore[return-value]

    model_config = default_config()


class TransactionUpdate(BaseModel):
    """Schema for updating a transaction."""

    amount: Decimal | None = Field(None, gt=0, description="Transaction amount")
    description: str | None = Field(None, description="Transaction description")
    category_id: str | None = Field(None, description="Category ID (UUID) or category name")
    transaction_date: datetime | None = Field(None, description="Transaction date")

    @field_validator("amount", mode="before")
    @classmethod
    def coerce_amount(cls, v: object) -> Decimal | None:
        if v is None:
            return None
        if isinstance(v, str):
            return Decimal(v)
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return v  # type: ignore[return-value]

    model_config = default_config()


class TransactionFilter(BaseModel):
    """Schema for filtering transactions."""

    category_id: UUID | None = Field(None, description="Filter by category ID")
    start_date: datetime | None = Field(None, description="Start date for filtering")
    end_date: datetime | None = Field(None, description="End date for filtering")
    min_amount: Decimal | None = Field(None, ge=0, description="Minimum amount")
    max_amount: Decimal | None = Field(None, ge=0, description="Maximum amount")
    limit: int = Field(
        default=100, ge=1, le=1000, description="Maximum number of results"
    )
    offset: int = Field(0, ge=0, description="Offset for pagination")

    model_config = default_config()


# Response schemas
class TransactionResponse(BaseModel):
    """Schema for transaction response."""

    id: UUID
    amount: Decimal
    description: str | None
    transaction_date: datetime
    category_id: UUID
    user_id: UUID

    model_config = default_config()


class TransactionListResponse(BaseModel):
    """Schema for list of transactions response."""

    transactions: list[TransactionResponse]
    total: int
    limit: int
    offset: int

    model_config = default_config()


class TransactionSummaryResponse(BaseModel):
    """Schema for transaction summary response."""

    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    period_start: datetime | None
    period_end: datetime | None

    model_config = default_config()
