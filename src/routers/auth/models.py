import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, String, types
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from database.base import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[UUID] = mapped_column(types.UUID, primary_key=True, default=uuid.uuid4)

    email: Mapped[str] = mapped_column(String(100), nullable=False)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    name: Mapped[str | None] = mapped_column(String(32), nullable=True)
    second_name: Mapped[str | None] = mapped_column(String(48), nullable=True)
    phone_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_verify: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    categories: Mapped[list["Category"]] = relationship(
        "Category", back_populates="user", lazy="select"
    )
