"""Article endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.article import Article
from app.schemas.article import (
    ArticleResponse,
    ArticleListResponse,
    ArticleUpdate,
    PublishRequest,
    PublishResult,
)
from app.services.shopify_service import publish_article
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/articles", tags=["articles"])


@router.get("", response_model=ArticleListResponse)
async def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """List articles with pagination."""
    query = select(Article)

    if status:
        query = query.where(Article.status == status)

    # Count total
    count_query = select(func.count(Article.id))
    if status:
        count_query = count_query.where(Article.status == status)

    result = await db.execute(count_query)
    total = result.scalar()

    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size))
    items = result.scalars().all()

    pages = (total + page_size - 1) // page_size

    return ArticleListResponse(
        total=total,
        page=page,
        pages=pages,
        items=[ArticleResponse.from_orm(item) for item in items],
    )


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: str, db: AsyncSession = Depends(get_db)):
    """Get article by ID."""
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    return ArticleResponse.from_orm(article)


@router.patch("/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: str,
    update: ArticleUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update article."""
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    # Update fields
    for field, value in update.dict(exclude_unset=True).items():
        setattr(article, field, value)

    await db.commit()
    await db.refresh(article)

    return ArticleResponse.from_orm(article)


@router.post("/{article_id}/publish", response_model=PublishResult)
async def publish_to_shopify(
    article_id: str,
    request: PublishRequest,
    db: AsyncSession = Depends(get_db),
):
    """Publish article to Shopify."""
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    try:
        publish_result = await publish_article(
            blog_id=request.blog_id,
            title=article.title,
            body=article.body,
            tags=request.tags,
            publish_now=request.publish_now,
        )

        article.shopify_article_id = publish_result["shopify_article_id"]
        article.shopify_url = publish_result["shopify_url"]
        article.published_at = publish_result["published_at"]
        article.status = "live"

        await db.commit()

        logger.info("article_published", article_id=article_id)

        return PublishResult(
            shopify_url=publish_result["shopify_url"],
            published_at=publish_result["published_at"],
        )
    except Exception as e:
        logger.error("article_publish_failed", article_id=article_id, error=str(e))
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{article_id}")
async def delete_article(article_id: str, db: AsyncSession = Depends(get_db)):
    """Delete article."""
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    await db.delete(article)
    await db.commit()

    return {"status": "deleted"}
