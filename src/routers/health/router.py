"""Health check router for monitoring application status."""

from fastapi import APIRouter, status
from sqlalchemy import text

from config import app_cfg
from database.dependencies import DbSession
from utils.responses import SuccessResponse
from utils.responses_schemas import SuccessResponse as SuccessResponseSchema

router = APIRouter()


@router.get(
    "/health",
    response_model=SuccessResponseSchema,
    status_code=status.HTTP_200_OK,
    tags=["health"],
)
async def health_check() -> SuccessResponse:
    """Basic health check endpoint."""
    return SuccessResponse(message="Service is healthy")


@router.get(
    "/health/db",
    response_model=SuccessResponseSchema,
    status_code=status.HTTP_200_OK,
    tags=["health"],
)
async def health_check_db(session: DbSession) -> SuccessResponse:
    """Database health check endpoint."""
    try:
        # Try to execute a simple query
        await session.execute(text("SELECT 1"))
        await session.commit()
        return SuccessResponse(message="Database connection is healthy")
    except Exception:
        await session.rollback()
        raise


@router.get(
    "/health/redis",
    response_model=SuccessResponseSchema,
    status_code=status.HTTP_200_OK,
    tags=["health"],
)
async def health_check_redis() -> SuccessResponse:
    """Redis health check endpoint."""
    try:
        from services.redis.rediska import redis_manager

        # Try to ping Redis
        result = await redis_manager.aget("health_check")
        if result is None:
            await redis_manager.aset(
                "health_check", b"ok", expire=app_cfg.health_check_ttl
            )
        return SuccessResponse(message="Redis connection is healthy")
    except Exception:
        raise


@router.get(
    "/health/full",
    response_model=SuccessResponseSchema,
    status_code=status.HTTP_200_OK,
    tags=["health"],
)
async def health_check_full(session: DbSession) -> SuccessResponse:
    """Full health check including all services."""
    checks = {
        "service": True,
        "database": False,
        "redis": False,
    }

    # Check database
    try:
        await session.execute(text("SELECT 1"))
        await session.commit()
        checks["database"] = True
    except Exception:
        await session.rollback()

    # Check Redis
    try:
        from services.redis.rediska import redis_manager

        await redis_manager.aget("health_check")
        checks["redis"] = True
    except Exception:
        pass

    all_healthy = all(checks.values())

    if not all_healthy:
        message = (
            f"Some services are unhealthy: {[k for k, v in checks.items() if not v]}"
        )
        return SuccessResponse(message=message)

    return SuccessResponse(message="All services are healthy")
