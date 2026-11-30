from redis.asyncio import Redis

from backend.app.core.config import settings

async def check_redis() -> bool:
    redis = Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
    )

    try:
        return await redis.ping()
    finally:
        await redis.aclose()