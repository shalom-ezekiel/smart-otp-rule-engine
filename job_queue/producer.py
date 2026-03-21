import asyncio

from arq import ArqRedis, create_pool

from job_queue.redis_settings import parse_redis_settings

_pool: ArqRedis | None = None
_pool_lock = asyncio.Lock()


async def get_pool() -> ArqRedis:
    global _pool
    if _pool is None:
        async with _pool_lock:
            if _pool is None:
                _pool = await create_pool(parse_redis_settings())
    return _pool


async def enqueue_otp_job(otp_id: int) -> None:
    redis = await get_pool()
    await redis.enqueue_job("process_otp", otp_id)


async def close_pool() -> None:
    global _pool
    async with _pool_lock:
        if _pool is not None:
            try:
                await _pool.aclose()
            finally:
                _pool = None
