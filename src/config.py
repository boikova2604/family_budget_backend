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


# Create instances
postgres_cfg = PostgresConfig()
jwt_cfg = JWTConfig()
redis_cfg = RedisConfig()

# Alias for compatibility with rediska.py
redis = redis_cfg
