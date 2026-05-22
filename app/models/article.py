"""Article model."""

from datetime import datetime
from enum import Enum
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, Boolean
from sqlalchemy.dialects.postgresql import ARRAY
from app.database import Base


class ArticleStatus(str, Enum):
    """Article publication status."""

    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    LIVE = "live"
    FAILED = "failed"


class Article(Base):
    """Article ORM model."""

    __tablename__ = "articles"

    id = Column(String, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    body = Column(Text, nullable=False)
    meta_title = Column(String(60), nullable=True)
    meta_description = Column(String(155), nullable=True)
    keywords = Column(ARRAY(String), nullable=True, default=[])
    word_count = Column(Integer, nullable=True)
    read_time = Column(String(20), nullable=True)
    seo_score = Column(Float, nullable=True)
    quality_score = Column(Float, nullable=True)
    article_type = Column(String(100), nullable=True)
    audience = Column(String(100), nullable=True)
    status = Column(String(20), default=ArticleStatus.DRAFT, index=True)
    shopify_article_id = Column(String(255), nullable=True, unique=True, index=True)
    shopify_blog_id = Column(String(255), nullable=True)
    shopify_url = Column(String(500), nullable=True)
    published_at = Column(DateTime, nullable=True)
    scheduled_at = Column(DateTime, nullable=True)
    pipeline_run_id = Column(String, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Article(id={self.id}, title={self.title}, status={self.status})>"
