"""Brand settings model."""

from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime
from app.database import Base


class BrandSettings(Base):
    """Brand voice and content guidelines."""

    __tablename__ = "brand_settings"

    id = Column(String, primary_key=True, default="default", index=True)
    brand_name = Column(String(255), nullable=False, default="LIGHT Health")
    brand_voice = Column(Text, nullable=True)
    content_pillars = Column(Text, nullable=True)
    system_prompt = Column(Text, nullable=True)
    keyword_pool = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<BrandSettings(id={self.id}, brand_name={self.brand_name})>"
