"""Article API schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ArticleCreate(BaseModel):
    """Create article."""

    title: str
    body: str
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    keywords: Optional[List[str]] = None
    article_type: Optional[str] = None
    audience: Optional[str] = None


class ArticleUpdate(BaseModel):
    """Update article."""

    title: Optional[str] = None
    body: Optional[str] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    slug: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class ArticleResponse(BaseModel):
    """Article response."""

    id: str
    title: str
    slug: str
    body: str
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    keywords: List[str] = []
    word_count: Optional[int] = None
    read_time: Optional[str] = None
    seo_score: Optional[float] = None
    quality_score: Optional[float] = None
    article_type: Optional[str] = None
    audience: Optional[str] = None
    status: str
    shopify_article_id: Optional[str] = None
    shopify_blog_id: Optional[str] = None
    shopify_url: Optional[str] = None
    published_at: Optional[datetime] = None
    scheduled_at: Optional[datetime] = None
    pipeline_run_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    """List articles response."""

    total: int
    page: int
    pages: int
    items: List[ArticleResponse]


class PublishRequest(BaseModel):
    """Publish request."""

    blog_id: str
    publish_now: bool = True
    scheduled_at: Optional[datetime] = None
    tags: Optional[List[str]] = None


class PublishResult(BaseModel):
    """Publish result."""

    shopify_url: str
    published_at: datetime
