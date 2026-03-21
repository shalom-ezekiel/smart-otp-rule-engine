import asyncio

import redis.asyncio as aioredis

from config import settings

# Shared Redis connection pool -> reused across the app lifecycle
_redis_pool: aioredis.Redis | None = None
_redis_init_lock = asyncio.Lock()


async def get_redis() -> aioredis.Redis:
    global _redis_pool
    if _redis_pool is None:
        async with _redis_init_lock:
            if _redis_pool is None:
                _redis_pool = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis_pool


async def close_redis() -> None:
    global _redis_pool
    if _redis_pool:
        await _redis_pool.aclose()
        _redis_pool = None
