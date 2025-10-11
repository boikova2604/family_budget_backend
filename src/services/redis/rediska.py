from redis.asyncio import Redis

from src import config

# Redis connection for text data
r: Redis = Redis(decode_responses=True, **config.redis.dict())
# Redis connection for binary data (tokens)
r_binary: Redis = Redis(decode_responses=False, **config.redis.dict())


class RedisController:
    @classmethod
    async def set_session(cls, token: str, session_id: str, ex: int = 5400) -> str:
        await r.set(session_id, token, ex=ex)
        return session_id

    @classmethod
    async def get_session(cls, session_id: str) -> str:
        return await r.get(session_id)

    @classmethod
    async def del_session(cls, session_id: str) -> None:
        await r.delete(session_id)

    @classmethod
    async def get_all_values(cls) -> dict | None:
        keys = await cls._get_all_keys()
        if len(keys) == 0:
            return
        values = await r.mget(*await cls._get_all_keys())
        return dict(zip(keys, values, strict=False))

    @classmethod
    async def _get_all_keys(cls) -> list[str]:
        return await r.keys("*")

    @classmethod
    async def aget(cls, key: str) -> bytes | None:
        """Get a value from Redis as bytes."""
        return await r_binary.get(key)

    @classmethod
    async def aset(
        cls, key: str, value: bytes | str, expire: int | None = None
    ) -> bool:
        """Set a value in Redis with optional expiration."""
        if isinstance(value, str):
            value = value.encode()
        if expire:
            await r_binary.setex(key, expire, value)
        else:
            await r_binary.set(key, value)
        return True

    @classmethod
    async def adelete(cls, key: str) -> bool:
        """Delete a key from Redis."""
        result = await r_binary.delete(key)
        return result > 0

    @classmethod
    async def aset_tokens_pipelined(
        cls,
        username: str,
        access_token_hash: bytes,
        access_ttl: int,
        refresh_token_hash: bytes,
        refresh_ttl: int,
    ) -> bool:
        """Store both access and refresh token hashes using Redis pipeline."""
        async with r_binary.pipeline() as pipe:
            await pipe.setex(
                f"user:{username}:token_hash", access_ttl, access_token_hash
            )
            await pipe.setex(
                f"refresh_token:{username}", refresh_ttl, refresh_token_hash
            )
            await pipe.execute()
        return True


# Alias for compatibility
redis_manager = RedisController()
