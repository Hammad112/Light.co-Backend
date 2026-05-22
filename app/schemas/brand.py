"""Brand API schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class BrandSettingsResponse(BaseModel):
    """Brand settings response."""

    id: str
    brand_name: str
    brand_voice: Optional[str] = None
    content_pillars: Optional[str] = None
    system_prompt: Optional[str] = None
    keyword_pool: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BrandSettingsUpdate(BaseModel):
    """Update brand settings."""

    brand_name: Optional[str] = None
    brand_voice: Optional[str] = None
    content_pillars: Optional[str] = None
    system_prompt: Optional[str] = None
    keyword_pool: Optional[str] = None
