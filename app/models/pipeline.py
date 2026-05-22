"""Pipeline execution models."""

from datetime import datetime
from enum import Enum
from sqlalchemy import Column, String, Text, Integer, DateTime, Boolean
from app.database import Base


class RunStatus(str, Enum):
    """Pipeline run status."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


class PipelineRun(Base):
    """Pipeline run tracking."""

    __tablename__ = "pipeline_runs"

    id = Column(String, primary_key=True, index=True)
    status = Column(String(20), default=RunStatus.PENDING, index=True)
    article_id = Column(String, nullable=True, index=True)
    keyword_id = Column(String, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<PipelineRun(id={self.id}, status={self.status})>"


class PipelineLog(Base):
    """Detailed pipeline execution logs."""

    __tablename__ = "pipeline_logs"

    id = Column(String, primary_key=True, index=True)
    pipeline_run_id = Column(String, nullable=False, index=True)
    step = Column(String(100), nullable=False)
    level = Column(String(20), default="info")
    message = Column(Text, nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<PipelineLog(pipeline_run_id={self.pipeline_run_id}, step={self.step})>"
