"""Generation endpoints with SSE streaming."""

import uuid
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.article import Article
from app.models.brand import BrandSettings
from app.schemas.generate import GenerateRequest
from app.services.claude_service import generate_article
from app.services.quality_service import score_article_quality
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/generate", tags=["generation"])


def _clip(value, limit):
    """Truncate a string to a DB column's max length; pass through None/non-strings."""
    if isinstance(value, str) and len(value) > limit:
        return value[:limit]
    return value


@router.post("")
async def generate_content(
    request: GenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate article with SSE streaming."""

    async def event_generator():
        try:
            # Get brand settings
            result = await db.execute(
                select(BrandSettings).where(BrandSettings.id == "default")
            )
            brand = result.scalar_one_or_none()
            brand_voice = brand.brand_voice if brand else "Professional health content writer"

            yield "data: {\"event\": \"progress\", \"data\": {\"step\": \"Starting generation\", \"percentage\": 5}}\n\n"

            # Generate article
            article_text = ""
            async for chunk in generate_article(
                keywords=request.keywords,
                brand_voice=brand_voice,
                article_type=request.article_type or "blog post",
                audience=request.audience or "health professionals",
                word_count=request.word_count or 1500,
            ):
                article_text += chunk
                yield f"data: {json.dumps({'event': 'streaming', 'data': {'chunk': chunk}})}\n\n"

            yield "data: {\"event\": \"progress\", \"data\": {\"step\": \"Article generated\", \"percentage\": 60}}\n\n"

            # Parse article
            try:
                start = article_text.find("{")
                end = article_text.rfind("}") + 1
                if start >= 0 and end > start:
                    article_json = json.loads(article_text[start:end])
                else:
                    article_json = {
                        "title": "Generated Article",
                        "meta_description": "Generated content",
                        "body": article_text,
                        "keywords_used": request.keywords,
                    }
            except Exception:
                article_json = {
                    "title": "Generated Article",
                    "meta_description": "Generated content",
                    "body": article_text,
                    "keywords_used": request.keywords,
                }

            # Create article in database
            article_id = str(uuid.uuid4())
            raw_title = article_json.get("title", "Generated Article")

            # Build a URL-safe, unique slug (the slug column is UNIQUE).
            slug_base = "".join(
                c for c in raw_title.lower().strip().replace(" ", "-")
                if c.isalnum() or c == "-"
            )[:200]
            slug = f"{slug_base or 'article'}-{article_id[:8]}"

            # Clip strings to their column limits so the model can't overflow them.
            article = Article(
                id=article_id,
                title=_clip(raw_title, 255),
                slug=slug,
                body=article_json.get("body", ""),
                meta_title=_clip(article_json.get("meta_title"), 60),
                meta_description=_clip(article_json.get("meta_description"), 155),
                keywords=article_json.get("keywords_used", request.keywords),
                article_type=_clip(request.article_type, 100),
                audience=_clip(request.audience, 100),
                word_count=len(article_json.get("body", "").split()),
                status="draft",
            )
            db.add(article)
            await db.commit()

            yield "data: {\"event\": \"progress\", \"data\": {\"step\": \"Article saved\", \"percentage\": 80}}\n\n"

            # Score article quality with Claude and persist the scores.
            try:
                yield "data: {\"event\": \"progress\", \"data\": {\"step\": \"Scoring quality\", \"percentage\": 90}}\n\n"
                score = await score_article_quality(
                    article_text=article.body,
                    brand_voice=brand_voice,
                    keywords=article.keywords or request.keywords,
                )
                article.seo_score = float(score.get("seo_score") or 0)
                article.quality_score = float(score.get("overall") or 0)
                await db.commit()
                yield f"data: {json.dumps({'event': 'quality', 'data': score})}\n\n"
            except Exception as score_err:
                logger.warning("quality_scoring_failed", error=str(score_err))

            complete_data = {
                "id": article.id,
                "article_id": article.id,
                "title": article.title,
                "slug": article.slug,
                "body": article.body,
                "meta_title": article.meta_title,
                "meta_description": article.meta_description,
                "keywords": article.keywords or [],
                "word_count": article.word_count,
                "seo_score": article.seo_score,
                "quality_score": article.quality_score,
                "status": article.status,
            }
            yield f"data: {json.dumps({'event': 'complete', 'data': complete_data})}\n\n"

        except Exception as e:
            logger.error("generation_failed", error=str(e))
            yield f"data: {json.dumps({'event': 'error', 'data': {'message': str(e)}})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
