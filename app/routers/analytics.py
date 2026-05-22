"""Analytics endpoints."""

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.article import Article

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview")
async def get_analytics_overview(db: AsyncSession = Depends(get_db)):
    """Get analytics overview."""
    # Total articles
    result = await db.execute(select(func.count(Article.id)))
    total_articles = result.scalar()

    # Published articles
    result = await db.execute(
        select(func.count(Article.id)).where(Article.status == "live")
    )
    published = result.scalar()

    # Average quality score
    result = await db.execute(
        select(func.avg(Article.quality_score)).where(Article.quality_score != None)
    )
    avg_quality = result.scalar() or 0

    # Average word count
    result = await db.execute(
        select(func.avg(Article.word_count)).where(Article.word_count != None)
    )
    avg_words = result.scalar() or 0

    return {
        "total_articles": total_articles or 0,
        "published": published or 0,
        "average_quality_score": round(float(avg_quality), 2),
        "average_word_count": round(float(avg_words), 2),
    }


@router.get("/timeline")
async def get_analytics_timeline(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
):
    """Get articles published over time."""
    start_date = datetime.utcnow() - timedelta(days=days)

    result = await db.execute(
        select(
            func.date(Article.published_at).label("date"),
            func.count(Article.id).label("count"),
        )
        .where(Article.published_at >= start_date)
        .where(Article.status == "live")
        .group_by(func.date(Article.published_at))
        .order_by(func.date(Article.published_at))
    )

    data = [{"date": str(row[0]), "count": row[1]} for row in result.all()]

    return {"timeline": data, "period_days": days}
