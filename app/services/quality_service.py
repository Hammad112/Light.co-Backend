"""Quality scoring service."""

from app.services.claude_service import score_article
import structlog

logger = structlog.get_logger(__name__)


async def score_article_quality(
    article_text: str,
    brand_voice: str,
    keywords: list[str],
) -> dict:
    """Score article quality with Claude."""
    result = await score_article(article_text, brand_voice, keywords)
    return result
