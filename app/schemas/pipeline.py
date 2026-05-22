"""Pipeline API schemas."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class PipelineLogResponse(BaseModel):
    """Pipeline log response."""

    id: str
    pipeline_run_id: str
    step: str
    level: str
    message: str
    details: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PipelineRunResponse(BaseModel):
    """Pipeline run response."""

    id: str
    status: str
    article_id: Optional[str] = None
    keyword_id: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class PipelineStatusResponse(BaseModel):
    """Pipeline status response."""

    runs: List[PipelineRunResponse]
    total_runs: int
    successful: int
    failed: int


class PipelineLogsResponse(BaseModel):
    """Pipeline logs response."""

    run_id: str
    logs: List[PipelineLogResponse]
