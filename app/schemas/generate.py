"""Generation API schemas."""

from typing import List, Optional
from pydantic import BaseModel


class GenerateRequest(BaseModel):
    """Article generation request."""

    keywords: List[str]
    article_type: Optional[str] = None
    audience: Optional[str] = None
    word_count: Optional[int] = 1500
    angle: Optional[str] = None
    internal_links: bool = True


class QualityScore(BaseModel):
    """Quality scoring result."""

    brand_score: float
    seo_score: float
    fact_score: float
    overall: float
    feedback: List[str]


class GenerateProgress(BaseModel):
    """Generation progress update."""

    step: str
    percentage: int
    message: str


class GenerateComplete(BaseModel):
    """Generation complete."""

    article_id: str
    title: str
    word_count: int
