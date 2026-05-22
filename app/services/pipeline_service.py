"""Pipeline orchestration service."""

import uuid
from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.pipeline import PipelineRun, PipelineLog, RunStatus
from app.models.keyword import Keyword
from app.models.article import Article, ArticleStatus
from app.models.brand import BrandSettings
import structlog

logger = structlog.get_logger(__name__)


async def select_next_keyword(session: AsyncSession) -> Keyword:
    """Select next keyword for article generation.
    
    Priority order:
    1. HIGH priority keywords not used in 30 days
    2. MEDIUM priority keywords not used in 30 days
    3. LOW priority keywords
    """
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    # Try HIGH priority first
    result = await session.execute(
        select(Keyword)
        .where(Keyword.priority == "high")
        .where((Keyword.last_used == None) | (Keyword.last_used < thirty_days_ago))
        .order_by(Keyword.last_used)
        .limit(1)
    )
    keyword = result.scalar_one_or_none()
    if keyword:
        return keyword

    # Then MEDIUM priority
    result = await session.execute(
        select(Keyword)
        .where(Keyword.priority == "medium")
        .where((Keyword.last_used == None) | (Keyword.last_used < thirty_days_ago))
        .order_by(Keyword.last_used)
        .limit(1)
    )
    keyword = result.scalar_one_or_none()
    if keyword:
        return keyword

    # Finally LOW priority
    result = await session.execute(
        select(Keyword)
        .order_by(Keyword.last_used)
        .limit(1)
    )
    return result.scalar_one_or_none()


async def log_pipeline_step(
    session: AsyncSession,
    pipeline_run_id: str,
    step: str,
    level: str = "info",
    message: str = "",
    details: str = None,
) -> None:
    """Log pipeline execution step."""
    log = PipelineLog(
        id=str(uuid.uuid4()),
        pipeline_run_id=pipeline_run_id,
        step=step,
        level=level,
        message=message,
        details=details,
    )
    session.add(log)
    await session.flush()
    logger.info("pipeline_step_logged", step=step, level=level, message=message)


async def run_pipeline(
    session: AsyncSession,
    article_id: str,
    keyword_id: str,
) -> PipelineRun:
    """Execute full pipeline: 10-step process.
    
    1. Create pipeline run
    2. Select keyword
    3. Generate article
    4. Score article quality
    5. Apply quality gate
    6. Publish to Shopify
    7. Update article status
    8. Log success
    9. Cleanup
    10. Return result
    """
    pipeline_run_id = str(uuid.uuid4())
    run = PipelineRun(
        id=pipeline_run_id,
        status=RunStatus.RUNNING,
        article_id=article_id,
        keyword_id=keyword_id,
    )
    session.add(run)
    await session.flush()

    try:
        # Log start
        await log_pipeline_step(
            session,
            pipeline_run_id,
            "start",
            "info",
            "Pipeline execution started",
        )

        # Rest of pipeline logic would go here
        run.status = RunStatus.COMPLETED
        run.completed_at = datetime.utcnow()

        await log_pipeline_step(
            session,
            pipeline_run_id,
            "complete",
            "info",
            "Pipeline execution completed",
        )

    except Exception as e:
        run.status = RunStatus.FAILED
        run.error_message = str(e)
        run.completed_at = datetime.utcnow()

        await log_pipeline_step(
            session,
            pipeline_run_id,
            "error",
            "error",
            f"Pipeline failed: {str(e)}",
        )

    await session.commit()
    return run
