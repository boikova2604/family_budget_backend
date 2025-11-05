import uuid
from decimal import Decimal
from uuid import UUID

from sqlalchemy import String, ForeignKey, Numeric, DateTime, Text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from database.base import Base
from routers.category.enums import CategoryType


class Transaction(Base):
    __tablename__ = "transactions"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    amount: Mapped[Decimal] = mapped_column(
        Numeric(precision=15, scale=2), nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    transaction_date: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    category_id: Mapped[UUID] = mapped_column(
        ForeignKey("budget.categories.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("budget.users.id", ondelete="CASCADE"), nullable=False
    )
    
    # Relationships
    category: Mapped["Category"] = relationship(
        "Category", back_populates="transactions", lazy="select"
    )
    user: Mapped["User"] = relationship("User", lazy="select")
