from fastapi import HTTPException, status

from services.redis.rediska import redis_manager


async def rate_limit(key: str, limit: int, window_seconds: int) -> None:
    """Simple sliding window rate limiter backed by Redis.

    Increments a counter with TTL for the window. If over limit, raise 429.
    """
    # Use Redis pipeline for atomicity (approximate)
    current = await redis_manager.aget(key)
    count = (
        int.from_bytes(current, "big") 
        if current and isinstance(current, (bytes, bytearray)) 
        else 0
    )
    if count >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
        )
    # Increment and set ttl if first hit
    new_value = (count + 1).to_bytes(4, "big")
    await redis_manager.aset(key, new_value, expire=window_seconds)
