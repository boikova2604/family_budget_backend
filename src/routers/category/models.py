import uuid
from uuid import UUID

from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base
from routers.category.enums import CategoryType


class Category(Base):
    __tablename__ = "categories"
    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category_type: Mapped[CategoryType] = mapped_column(
        ENUM(CategoryType), nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("budget.users.id", ondelete="CASCADE"), nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship(
        "User", back_populates="categories", lazy="select"
    )
    transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction", back_populates="category", lazy="select"
    )
