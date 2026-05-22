"""Pipeline control endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.pipeline import PipelineRun, PipelineLog
from app.schemas.pipeline import (
    PipelineRunResponse,
    PipelineStatusResponse,
    PipelineLogsResponse,
    PipelineLogResponse,
)
from app.services.pipeline_service import run_pipeline
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.post("/run")
async def trigger_pipeline(
    article_id: str = Query(...),
    keyword_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Trigger pipeline execution."""
    try:
        run = await run_pipeline(db, article_id, keyword_id)
        return PipelineRunResponse.from_orm(run)
    except Exception as e:
        logger.error("pipeline_trigger_failed", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/status", response_model=PipelineStatusResponse)
async def get_pipeline_status(db: AsyncSession = Depends(get_db)):
    """Get pipeline status and statistics."""
    result = await db.execute(select(PipelineRun))
    runs = result.scalars().all()

    total = len(runs)
    successful = sum(1 for r in runs if r.status == "completed")
    failed = sum(1 for r in runs if r.status == "failed")

    return PipelineStatusResponse(
        runs=[PipelineRunResponse.from_orm(r) for r in runs[:10]],
        total_runs=total,
        successful=successful,
        failed=failed,
    )


@router.get("/runs", response_model=list[PipelineRunResponse])
async def list_pipeline_runs(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List pipeline runs with pagination."""
    offset = (page - 1) * page_size
    result = await db.execute(
        select(PipelineRun)
        .order_by(PipelineRun.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    runs = result.scalars().all()
    return [PipelineRunResponse.from_orm(r) for r in runs]


@router.get("/runs/{run_id}/logs", response_model=PipelineLogsResponse)
async def get_pipeline_logs(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get logs for a pipeline run."""
    result = await db.execute(
        select(PipelineLog)
        .where(PipelineLog.pipeline_run_id == run_id)
        .order_by(PipelineLog.created_at)
    )
    logs = result.scalars().all()

    return PipelineLogsResponse(
        run_id=run_id,
        logs=[PipelineLogResponse.from_orm(l) for l in logs],
    )
