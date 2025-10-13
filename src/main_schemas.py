"""Main schemas for the application."""

from pydantic import BaseModel


class User(BaseModel):
    """User schema."""

    id: str
    email: str
    name: str | None = None
    second_name: str | None = None
    phone_number: str | None = None
    is_verify: bool = False
