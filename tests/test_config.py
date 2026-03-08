"""Tests for configuration module."""

from config import (
    AppConfig,
    CookieConfig,
    CORSConfig,
    JWTConfig,
    PostgresConfig,
    RedisConfig,
)


class TestPostgresConfig:
    """Test cases for PostgresConfig."""

    def test_default_values(self):
        cfg = PostgresConfig()
        assert "postgresql+asyncpg" in cfg.url
        assert cfg.database_engine_pool_size == 5
        assert cfg.database_engine_max_overflow == 10
        assert cfg.database_engine_pool_ping is True

    def test_pool_timeout_is_int(self):
        cfg = PostgresConfig()
        assert isinstance(cfg.database_engine_pool_timeout, int)


class TestJWTConfig:
    """Test cases for JWTConfig."""

    def test_default_algorithm(self):
        cfg = JWTConfig()
        assert cfg.jwt_algorithm == "HS256"

    def test_default_expiration(self):
        cfg = JWTConfig()
        assert cfg.jwt_exp == 900


class TestRedisConfig:
    """Test cases for RedisConfig."""

    def test_dict_returns_correct_keys(self):
        cfg = RedisConfig()
        d = cfg.dict()
        assert "host" in d
        assert "port" in d
        assert "password" in d
        assert "db" in d

    def test_default_port(self):
        cfg = RedisConfig()
        assert cfg.port == 6379


class TestCORSConfig:
    """Test cases for CORSConfig."""

    def test_allow_origins_includes_frontend(self):
        cfg = CORSConfig()
        assert cfg.frontend_origin in cfg.allow_origins

    def test_allow_methods(self):
        cfg = CORSConfig()
        methods = cfg.allow_methods
        assert "GET" in methods
        assert "POST" in methods
        assert "DELETE" in methods


class TestCookieConfig:
    """Test cases for CookieConfig."""

    def test_default_cookie_names(self):
        cfg = CookieConfig()
        assert cfg.access_cookie_name == "access_token"
        assert cfg.refresh_cookie_name == "refresh_token"

    def test_default_paths(self):
        cfg = CookieConfig()
        assert cfg.access_path == "/api"
        assert cfg.refresh_path == "/api/auth"

    def test_default_samesite(self):
        cfg = CookieConfig()
        assert cfg.samesite_access == "lax"
        assert cfg.samesite_refresh == "strict"


class TestAppConfig:
    """Test cases for AppConfig."""

    def test_default_pagination(self):
        cfg = AppConfig()
        assert cfg.default_page_limit == 100
        assert cfg.max_page_limit == 1000

    def test_default_rate_limits(self):
        cfg = AppConfig()
        assert cfg.login_rate_limit == 10
        assert cfg.refresh_rate_limit == 20
