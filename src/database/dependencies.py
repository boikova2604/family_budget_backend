from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.core import get_db

DbSession = Annotated[AsyncSession, Depends(get_db)]


# Alternative alias
def get_session(request: Request) -> AsyncSession:
    """Get database session from request state."""
    return get_db(request)  # type: ignore[return-value]
