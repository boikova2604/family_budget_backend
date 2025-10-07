import uuid
from uuid import UUID

from sqlalchemy import String, types
from sqlalchemy.orm import Mapped, mapped_column

from src.database.core import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[UUID] = mapped_column(types.UUID, primary_key=True, default=uuid.uuid4)

    email: Mapped[str] = mapped_column(String(100), nullable=False)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    name: Mapped[str | None] = mapped_column(String(32), nullable=True)
    second_name: Mapped[str | None] = mapped_column(String(48), nullable=True)
