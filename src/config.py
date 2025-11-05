"""Configuration settings for the application."""

import os
from dataclasses import dataclass


@dataclass
class PostgresConfig:
    """PostgreSQL configuration."""

    url: str = os.getenv(
        "POSTGRES_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"
    )
    database_engine_pool_timeout: int = int(os.getenv("POSTGRES_POOL_TIMEOUT", "30"))
    database_engine_pool_recycle: int = int(os.getenv("POSTGRES_POOL_RECYCLE", "3600"))
    database_engine_pool_size: int = int(os.getenv("POSTGRES_POOL_SIZE", "5"))
    database_engine_max_overflow: int = int(os.getenv("POSTGRES_MAX_OVERFLOW", "10"))
    database_engine_pool_ping: bool = (
        os.getenv("POSTGRES_POOL_PING", "true").lower() == "true"
    )
    database_echo: bool = os.getenv("POSTGRES_ECHO", "false").lower() == "true"


@dataclass
class JWTConfig:
    """JWT configuration."""

    jwt_secret: str = os.getenv("JWT_SECRET", "your-secret-key")
    jwt_algorithm: str = os.getenv("JWT_ALG", "HS256")
    jwt_exp: int = int(os.getenv("ACCESS_TTL_SECONDS", "900"))


@dataclass
class RedisConfig:
    """Redis configuration."""

    host: str = os.getenv("REDIS_HOST", "localhost")
    port: int = int(os.getenv("REDIS_PORT", "6379"))
    password: str = os.getenv("REDIS_PASSWORD", "password")
    db: int = int(os.getenv("REDIS_DB", "0"))

    def dict(self) -> dict:
        """Return configuration as dictionary for Redis client."""
        return {
            "host": self.host,
            "port": self.port,
            "password": self.password,
            "db": self.db,
        }


# CORS configuration
@dataclass
class CORSConfig:
    """CORS configuration."""

    # Single origin commonly used by SPA frontend
    frontend_origin: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:8080")
    # Optional comma-separated list of extra origins
    extra_origins: str = os.getenv("CORS_EXTRA_ORIGINS", "")

    @property
    def allow_origins(self) -> list[str]:
        extras = [x.strip() for x in self.extra_origins.split(",") if x.strip()]
        return [self.frontend_origin, *extras]

    # Allowed methods/headers (fixed sensible defaults)
    allow_methods: tuple[str, ...] = (
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    )
    allow_headers: tuple[str, ...] = (
        "Content-Type",
        "X-CSRF-Token",
        "Authorization",
    )


# Cookie configuration
@dataclass
class CookieConfig:
    """Cookie attributes for access/refresh tokens."""

    secure: bool = os.getenv("COOKIE_SECURE", "true").lower() == "true"
    domain: str | None = os.getenv("COOKIE_DOMAIN") or None

    access_cookie_name: str = os.getenv("ACCESS_COOKIE_NAME", "access_token")
    refresh_cookie_name: str = os.getenv("REFRESH_COOKIE_NAME", "refresh_token")

    access_path: str = os.getenv("ACCESS_COOKIE_PATH", "/api")
    refresh_path: str = os.getenv("REFRESH_COOKIE_PATH", "/api/auth")

    samesite_access: str = os.getenv("ACCESS_COOKIE_SAMESITE", "lax")
    samesite_refresh: str = os.getenv("REFRESH_COOKIE_SAMESITE", "strict")


# Create instances
postgres_cfg = PostgresConfig()
jwt_cfg = JWTConfig()
redis_cfg = RedisConfig()

# Alias for compatibility with rediska.py
redis = redis_cfg

# Global configs
cors_cfg = CORSConfig()
cookie_cfg = CookieConfig()
