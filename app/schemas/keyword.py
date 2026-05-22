"""Keyword API schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class KeywordCreate(BaseModel):
    """Create keyword."""

    text: str
    priority: str = "medium"


class KeywordUpdate(BaseModel):
    """Update keyword."""

    text: Optional[str] = None
    priority: Optional[str] = None


class KeywordResponse(BaseModel):
    """Keyword response."""

    id: str
    text: str
    priority: str
    used_count: int
    last_used: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class KeywordListResponse(BaseModel):
    """List keywords response."""

    total: int
    page: int
    pages: int
    items: list[KeywordResponse]
