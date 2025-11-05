"""
Database session middleware для автоматического управления транзакциями
"""

from typing import Any

from fastapi import HTTPException, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import BaseHTTPMiddleware

from database.core import engine
from utils.logger import get_logger

logger = get_logger(__name__)


class DBSessionMiddleware(BaseHTTPMiddleware):
    """
    Middleware для управления сессиями базы данных

    Автоматически создает сессию для каждого запроса,
    коммитит транзакцию при успешном выполнении,
    откатывает при ошибке и закрывает сессию в любом случае.
    """

    async def dispatch(self, request: Request, call_next: Any) -> Any:
        """Обработка запроса с управлением сессией БД"""
        async with AsyncSession(engine) as session:
            # Set search_path to budget schema for this session
            # This is a session-level setting, no commit needed
            await session.execute(text("SET search_path TO budget, public"))
            
            # Добавляем сессию в state запроса для доступа в handlers
            request.state.db = session

            try:
                # Выполняем запрос
                response = await call_next(request)

                # Коммитим транзакцию при успешном выполнении
                await session.commit()
                return response

            except HTTPException:
                # HTTP exceptions should not rollback transaction
                # They are expected errors and should be handled by FastAPI
                await session.rollback()
                raise
            except Exception as e:
                # Откатываем транзакцию при ошибке
                await session.rollback()
                logger.error(
                    f"Database transaction rolled back due to error: {e}",
                    exc_info=True,
                )
                raise

            finally:
                # Закрываем сессию в любом случае
                await session.close()
