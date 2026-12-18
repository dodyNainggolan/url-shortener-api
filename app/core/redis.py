from typing import Optional
from upstash_redis import Redis
from app.core.config import settings

def get_redis_client() -> Optional[Redis]:
    if not settings.UPSTASH_REDIS_REST_URL or not settings.UPSTASH_REDIS_REST_TOKEN:
        return None
    return Redis(
        url = settings.UPSTASH_REDIS_REST_URL,
        token= settings.UPSTASH_REDIS_REST_TOKEN,
    )

redis_client = get_redis_client()