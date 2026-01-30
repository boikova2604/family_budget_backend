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


# Email / SMTP configuration (for verification, password reset, notifications)
@dataclass
class EmailConfig:
    """SMTP configuration for sending emails."""

    enabled: bool = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
    host: str = os.getenv("SMTP_HOST", "localhost")
    port: int = int(os.getenv("SMTP_PORT", "1025"))
    user: str = os.getenv("SMTP_USER", "")
    password: str = os.getenv("SMTP_PASSWORD", "")
    from_email: str = os.getenv("SMTP_FROM", "noreply@localhost")
    from_name: str = os.getenv("SMTP_FROM_NAME", "Family Budget")
    use_tls: bool = os.getenv("SMTP_USE_TLS", "false").lower() == "true"
    timeout: int = int(os.getenv("SMTP_TIMEOUT", "10"))
    # Base URL for links in emails (e.g. https://app.example.com)
    frontend_base_url: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


# Application configuration
@dataclass
class AppConfig:
    """Application-wide configuration constants."""

    # Pagination defaults
    default_page_limit: int = int(os.getenv("DEFAULT_PAGE_LIMIT", "100"))
    max_page_limit: int = int(os.getenv("MAX_PAGE_LIMIT", "1000"))

    # Token expiration defaults
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))

    # Rate limiting defaults
    login_rate_limit: int = int(os.getenv("LOGIN_RATE_LIMIT", "10"))
    login_rate_window_seconds: int = int(os.getenv("LOGIN_RATE_WINDOW", "60"))
    refresh_rate_limit: int = int(os.getenv("REFRESH_RATE_LIMIT", "20"))
    refresh_rate_window_seconds: int = int(os.getenv("REFRESH_RATE_WINDOW", "60"))

    # Health check defaults
    health_check_ttl: int = int(os.getenv("HEALTH_CHECK_TTL", "10"))


# Create instances
postgres_cfg = PostgresConfig()
jwt_cfg = JWTConfig()
redis_cfg = RedisConfig()
email_cfg = EmailConfig()

# Alias for compatibility with rediska.py
redis = redis_cfg

# Global configs
cors_cfg = CORSConfig()
cookie_cfg = CookieConfig()
app_cfg = AppConfig()
