from typing import List, Dict, Union
from redis.asyncio import Redis
from src import config

r: Redis = Redis(decode_responses=True, **config.redis.dict())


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
    async def get_all_values(cls) -> Union[Dict, None]:
        keys = await cls._get_all_keys()
        if len(keys) == 0:
            return
        values = await r.mget(*await cls._get_all_keys())
        return dict(zip(keys, values))

    @classmethod
    async def _get_all_keys(cls) -> List[str]:
        return await r.keys("*")