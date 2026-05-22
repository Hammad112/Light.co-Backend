"""Dashboard endpoints."""

from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.article import Article

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Aggregate the headline numbers shown on the dashboard stat cards."""
    now = datetime.utcnow()
    month_start = datetime(now.year, now.month, 1)

    # Articles published (status live) so far this month
    result = await db.execute(
        select(func.count(Article.id))
        .where(Article.status == "live")
        .where(Article.published_at >= month_start)
    )
    articles_this_month = result.scalar() or 0

    # Average SEO score across all scored articles
    result = await db.execute(
        select(func.avg(Article.seo_score)).where(Article.seo_score != None)  # noqa: E711
    )
    avg_seo = result.scalar() or 0

    # Articles currently live (published to Shopify)
    result = await db.execute(
        select(func.count(Article.id)).where(Article.status == "live")
    )
    shopify_live = result.scalar() or 0

    # Distinct keywords across all articles
    result = await db.execute(select(Article.keywords))
    all_keywords = set()
    for (kw_list,) in result.all():
        if kw_list:
            all_keywords.update(kw_list)
    keywords_tracked = len(all_keywords)

    return {
        "articlesPublishedThisMonth": articles_this_month,
        "avgSeoScore": round(float(avg_seo), 1),
        "shopifyPostsLive": shopify_live,
        "keywordsTracked": keywords_tracked,
    }
