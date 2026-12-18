from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.redis import redis_client
from app.db.session import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    db_status = "connected"
    redis_status = "disabled"

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "waking_up"

    if redis_client:
        try:
            redis_client.ping()
            redis_status = "connected"
        except Exception:
            redis_status = "unavailable"

    return {
        "status": "ok",
        "database": db_status,
        "redis": redis_status,
    }