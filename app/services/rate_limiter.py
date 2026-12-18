from fastapi import HTTPException, Request, status
from app.core.config import settings
from app.core.redis import redis_client


def check_rate_limit(request: Request) -> None:
    if not redis_client:
        return

    forwarded_for = request.headers.get("x-forwarded-for")
    client_ip = (
        forwarded_for.split(",")[0].strip()
        if forwarded_for
        else (request.client.host if request.client else "unknown")
    )
    key = f"rate_limit:shorten:{client_ip}"

    try:
        current_count = redis_client.incr(key)
        if current_count == 1:
            redis_client.expire(key, settings.RATE_LIMIT_WINDOW_SECONDS)

        if current_count > settings.RATE_LIMIT_MAX_REQUESTS:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    f"Terlalu banyak permintaan. Maksimal "
                    f"{settings.RATE_LIMIT_MAX_REQUESTS} link per "
                    f"{settings.RATE_LIMIT_WINDOW_SECONDS} detik."
                ),
            )
    except HTTPException:
        raise
    except Exception:
        # Jika Redis bermasalah sementara, jangan memblokir pengguna
        return