import redis.asyncio as aioredis
import json
from core.config import get_settings

settings = get_settings()
_redis_client = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client


async def cache_get(key: str):
    r = await get_redis()
    value = await r.get(key)
    if value:
        return json.loads(value)
    return None


async def cache_set(key: str, data: dict, ttl: int = None):
    r = await get_redis()
    ttl = ttl or settings.CACHE_TTL_SECONDS
    await r.setex(key, ttl, json.dumps(data))


async def cache_delete(key: str):
    r = await get_redis()
    await r.delete(key)
