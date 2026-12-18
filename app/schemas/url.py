from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class URLCreate(BaseModel):
    original_url: HttpUrl
    custom_alias: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=20,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Opsional. Hanya huruf, angka, strip (-), atau underscore (_).",
    )


class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClickLogItem(BaseModel):
    clicked_at: datetime
    user_agent: Optional[str] = None
    referer: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class URLAnalyticsResponse(BaseModel):
    short_code: str
    original_url: str
    total_clicks: int
    created_at: datetime
    recent_clicks: list[ClickLogItem]