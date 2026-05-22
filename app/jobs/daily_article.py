"""Daily article generation job."""

from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.keyword import Keyword
from app.services.pipeline_service import select_next_keyword, run_pipeline
import structlog
import uuid

logger = structlog.get_logger(__name__)

scheduler = AsyncIOScheduler()


async def daily_article_job():
    """Generate article daily at 06:00 UTC."""
    async with AsyncSessionLocal() as session:
        try:
            logger.info("daily_article_job_started")

            # Select keyword
            keyword = await select_next_keyword(session)
            if not keyword:
                logger.warning("no_keywords_available")
                return

            # Run pipeline
            article_id = str(uuid.uuid4())
            await run_pipeline(session, article_id, keyword.id)

            logger.info("daily_article_job_completed", keyword_id=keyword.id)

        except Exception as e:
            logger.error("daily_article_job_failed", error=str(e))


def start_scheduler():
    """Start APScheduler."""
    try:
        if not scheduler.running:
            scheduler.add_job(
                daily_article_job,
                "cron",
                hour=6,
                minute=0,
                id="daily_article",
                name="Daily Article Generation",
            )
            scheduler.start()
            logger.info("scheduler_started")
    except Exception as e:
        logger.error("scheduler_startup_failed", error=str(e))


def stop_scheduler():
    """Stop APScheduler."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("scheduler_stopped")
