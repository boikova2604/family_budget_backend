import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import HTTPException, status
from jwt import PyJWTError
from passlib.context import CryptContext

from config import jwt_cfg
from services.redis.rediska import redis_manager
from utils.logger import get_logger

logger = get_logger(__name__)

ACCESS_TOKEN_EXPIRE_SECONDS = jwt_cfg.jwt_exp
REFRESH_TOKEN_EXPIRE_DAYS = 30  # Default 30 days for refresh tokens
# TODO: Switch to timezone-aware timestamps (datetime.now(datetime.UTC)) and avoid utcnow()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(seconds=ACCESS_TOKEN_EXPIRE_SECONDS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, jwt_cfg.jwt_secret, algorithm=jwt_cfg.jwt_algorithm
    )
    return encoded_jwt  # type: ignore[return-value]


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a refresh token with longer expiration time"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    # Add token type and expiration
    to_encode.update(
        {
            "exp": expire,
            "type": "refresh",
            "jti": secrets.token_urlsafe(32),  # Unique token ID
        }
    )

    encoded_jwt = jwt.encode(
        to_encode, jwt_cfg.jwt_secret, algorithm=jwt_cfg.jwt_algorithm
    )
    return encoded_jwt  # type: ignore[return-value]


def hash_token(token: str) -> bytes:
    """Hash a token for secure storage (binary)."""
    return hashlib.sha256(token.encode()).digest()


async def verify_refresh_token(token: str) -> dict[str, Any]:
    """Verify and decode a refresh token using a single Redis read."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token, jwt_cfg.jwt_secret, algorithms=[jwt_cfg.jwt_algorithm]
        )

        # Check if it's a refresh token
        if payload.get("type") != "refresh":
            logger.warning("Token is not a refresh token")
            raise credentials_exception

        username: str = payload.get("sub")  # type: ignore[assignment]
        if username is None:
            logger.warning("Username is None in refresh token payload")
            raise credentials_exception

        # Check if refresh token exists in Redis (by hash) using a single call
        # TODO: Implement refresh token reuse detection: store jti and revoke old on rotation,
        #       if a revoked/old token is presented, block and alert.
        token_hash = hash_token(token)
        stored_hash = await redis_manager.aget(f"refresh_token:{username}")
        # stored_hash may be bytes (preferred) or None
        if isinstance(stored_hash, bytes):
            ok = secrets.compare_digest(stored_hash, token_hash)
        else:
            ok = False
        if not ok:
            logger.warning(f"Refresh token not found or invalid for user {username}")
            raise credentials_exception

        return {"username": username, "jti": payload.get("jti")}

    except PyJWTError as e:
        logger.warning(f"verify_refresh_token: PyJWTError: {e}")
        raise credentials_exception from e


async def verify_token(token: str) -> str:
    """Validate access token and confirm existence in Redis with a single read.

    - Decodes JWT to extract username.
    - Performs exactly one Redis GET to compare with provided token.
    """
    username, _ = await verify_token_with_payload(token)
    return username


async def verify_token_with_payload(token: str) -> tuple[str, dict]:
    """Validate access token and return both username and JWT payload.

    - Decodes JWT to extract username and payload.
    - Performs exactly one Redis GET to compare with provided token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalid or expired",
    )
    logger.debug("verify_token: received token")
    try:
        payload = jwt.decode(
            token, jwt_cfg.jwt_secret, algorithms=[jwt_cfg.jwt_algorithm]
        )
        username: str = payload.get("sub")  # type: ignore[assignment]
        if username is None:
            logger.warning("verify_token: username is None in payload")
            raise credentials_exception

        # Compare hashed token to stored hash in Redis (binary-safe)
        stored_hash = await redis_manager.aget(f"user:{username}:token_hash")
        computed_hash = hash_token(token)
        if isinstance(stored_hash, bytes):
            ok = secrets.compare_digest(stored_hash, computed_hash)
        else:
            ok = False
        if not ok:
            logger.warning("verify_token: token not present/mismatch in redis")
            raise credentials_exception

        return username, payload
    except PyJWTError as e:
        logger.warning(f"verify_token: PyJWTError: {e}")
        raise credentials_exception from e
