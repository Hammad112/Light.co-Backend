"""Keyword model."""

from datetime import datetime
from enum import Enum
from sqlalchemy import Column, String, Integer, DateTime
from app.database import Base


class KeywordPriority(str, Enum):
    """Keyword priority level."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Keyword(Base):
    """Keyword ORM model."""

    __tablename__ = "keywords"

    id = Column(String, primary_key=True, index=True)
    text = Column(String(255), nullable=False, unique=True, index=True)
    priority = Column(String(20), default=KeywordPriority.MEDIUM, index=True)
    used_count = Column(Integer, default=0)
    last_used = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<Keyword(text={self.text}, priority={self.priority}, used_count={self.used_count})>"
