"""Brand settings endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.brand import BrandSettings
from app.schemas.brand import BrandSettingsResponse, BrandSettingsUpdate
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/brand", tags=["brand"])


@router.get("", response_model=BrandSettingsResponse)
async def get_brand_settings(db: AsyncSession = Depends(get_db)):
    """Get brand settings."""
    result = await db.execute(select(BrandSettings).where(BrandSettings.id == "default"))
    settings = result.scalar_one_or_none()

    if not settings:
        # Create default
        settings = BrandSettings(id="default")
        db.add(settings)
        await db.commit()

    return BrandSettingsResponse.from_orm(settings)


@router.put("", response_model=BrandSettingsResponse)
async def update_brand_settings(
    update: BrandSettingsUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update brand settings."""
    result = await db.execute(select(BrandSettings).where(BrandSettings.id == "default"))
    settings = result.scalar_one_or_none()

    if not settings:
        settings = BrandSettings(id="default")
        db.add(settings)

    for field, value in update.dict(exclude_unset=True).items():
        setattr(settings, field, value)

    await db.commit()
    await db.refresh(settings)

    logger.info("brand_settings_updated")

    return BrandSettingsResponse.from_orm(settings)
