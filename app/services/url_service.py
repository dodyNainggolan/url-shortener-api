from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.base62 import encode_base62
from app.core.config import settings
from app.core.redis import redis_client
from app.db.session import SessionLocal
from app.models.url import ClickLog, ShortURL
from app.schemas.url import URLCreate

RESERVED_CODES = {"docs", "redoc", "openapi.json", "health", "shorten", "analytics"}


def _cache_key(short_code: str) -> str:
    return f"url:{short_code}"


def create_short_url(db: Session, payload: URLCreate) -> ShortURL:
    original_url_str = str(payload.original_url)

    if payload.custom_alias:
        alias = payload.custom_alias.strip()
        if alias.lower() in RESERVED_CODES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Alias '{alias}' tidak boleh digunakan karena merupakan rute sistem.",
            )

        existing = db.query(ShortURL).filter(ShortURL.short_code == alias).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Alias '{alias}' sudah digunakan. Silakan pilih alias lain.",
            )

        record = ShortURL(
            short_code=alias,
            original_url=original_url_str,
            is_custom=True,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
    else:
        record = ShortURL(
            short_code=None,
            original_url=original_url_str,
            is_custom=False,
        )
        db.add(record)
        db.flush()  # Dapatkan auto-increment ID terlebih dahulu
        record.short_code = encode_base62(record.id)
        db.commit()
        db.refresh(record)

    # Simpan langsung ke cache Redis (write-through ringan)
    if redis_client and record.short_code:
        try:
            redis_client.set(
                _cache_key(record.short_code),
                record.original_url,
                ex=settings.CACHE_TTL_SECONDS,
            )
        except Exception:
            pass

    return record


def resolve_original_url(db: Session, short_code: str) -> str:
    # 1. Cek Redis Cache terlebih dahulu (Cache-Aside)
    if redis_client:
        try:
            cached_url = redis_client.get(_cache_key(short_code))
            if cached_url:
                return str(cached_url)
        except Exception:
            pass

    # 2. Cache miss -> ambil dari PostgreSQL Neon
    record = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL tidak ditemukan.",
        )

    # 3. Isi kembali cache Redis agar request berikutnya instan
    if redis_client:
        try:
            redis_client.set(
                _cache_key(short_code),
                record.original_url,
                ex=settings.CACHE_TTL_SECONDS,
            )
        except Exception:
            pass

    return record.original_url


def record_click(
    short_code: str,
    ip_address: Optional[str],
    user_agent: Optional[str],
    referer: Optional[str],
) -> None:
    """Dijalankan di background task dengan sesi DB terpisah agar redirect tetap cepat."""
    db = SessionLocal()
    try:
        record = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()
        if not record:
            return

        record.clicks_count += 1
        click = ClickLog(
            url_id=record.id,
            ip_address=ip_address,
            user_agent=user_agent[:512] if user_agent else None,
            referer=referer[:512] if referer else None,
        )
        db.add(click)
        db.commit()
    finally:
        db.close()


def get_url_analytics(db: Session, short_code: str) -> dict:
    record = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL tidak ditemukan.",
        )

    recent_clicks = (
        db.query(ClickLog)
        .filter(ClickLog.url_id == record.id)
        .order_by(ClickLog.clicked_at.desc())
        .limit(20)
        .all()
    )

    return {
        "short_code": record.short_code,
        "original_url": record.original_url,
        "total_clicks": record.clicks_count,
        "created_at": record.created_at,
        "recent_clicks": recent_clicks,
    }