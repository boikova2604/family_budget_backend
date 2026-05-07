"""SQLAlchemy models for recurring budget templates and monthly overrides."""

import uuid
from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Boolean, Date, ForeignKey, Integer, Numeric, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base
from routers.recurring.enums import RecurringKind


class RecurringEntry(Base):
    """Template line (e.g. salary) — optional per-month overrides in RecurringOverride."""

    __tablename__ = "recurring_entries"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("budget.users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[RecurringKind] = mapped_column(
        SAEnum(RecurringKind, native_enum=False, length=16),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(precision=15, scale=2), nullable=False
    )
    category_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("budget.categories.id", ondelete="SET NULL"), nullable=True
    )
    day_of_month: Mapped[int | None] = mapped_column(Integer, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    start_month: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_month: Mapped[date | None] = mapped_column(Date, nullable=True)

    overrides: Mapped[list["RecurringOverride"]] = relationship(
        "RecurringOverride",
        back_populates="recurring",
        lazy="select",
        cascade="all, delete-orphan",
    )


class RecurringOverride(Base):
    """Per-month override for a recurring template (first day of month)."""

    __tablename__ = "recurring_overrides"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    recurring_id: Mapped[UUID] = mapped_column(
        ForeignKey("budget.recurring_entries.id", ondelete="CASCADE"), nullable=False
    )
    year_month: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(
        Numeric(precision=15, scale=2), nullable=True
    )
    skipped: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    recurring: Mapped["RecurringEntry"] = relationship(
        "RecurringEntry", back_populates="overrides", lazy="select"
    )
