from fastapi import APIRouter, BackgroundTasks, Depends, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.schemas.url import URLAnalyticsResponse, URLCreate, URLResponse
from app.services import rate_limiter, url_service

router = APIRouter(tags=["URL Shortener"])


@router.post("/shorten", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
def shorten_url(
    payload: URLCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    rate_limiter.check_rate_limit(request)
    record = url_service.create_short_url(db, payload)
    base_url = settings.BASE_URL.rstrip("/")

    return URLResponse(
        short_code=record.short_code,
        short_url=f"{base_url}/{record.short_code}",
        original_url=record.original_url,
        created_at=record.created_at,
    )


@router.get("/analytics/{short_code}", response_model=URLAnalyticsResponse)
def get_analytics(short_code: str, db: Session = Depends(get_db)):
    return url_service.get_url_analytics(db, short_code)


@router.get("/{short_code}", status_code=status.HTTP_302_FOUND)
def redirect_to_original(
    short_code: str,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    original_url = url_service.resolve_original_url(db, short_code)

    forwarded_for = request.headers.get("x-forwarded-for")
    client_ip = (
        forwarded_for.split(",")[0].strip()
        if forwarded_for
        else (request.client.host if request.client else None)
    )

    background_tasks.add_task(
        url_service.record_click,
        short_code=short_code,
        ip_address=client_ip,
        user_agent=request.headers.get("user-agent"),
        referer=request.headers.get("referer"),
    )

    return RedirectResponse(url=original_url, status_code=status.HTTP_302_FOUND)