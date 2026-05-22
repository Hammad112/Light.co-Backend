"""Keyword management endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.keyword import Keyword
from app.schemas.keyword import (
    KeywordCreate,
    KeywordUpdate,
    KeywordResponse,
    KeywordListResponse,
)
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/api/keywords", tags=["keywords"])


@router.get("", response_model=KeywordListResponse)
async def list_keywords(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    priority: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """List keywords with pagination."""
    query = select(Keyword)

    if priority:
        query = query.where(Keyword.priority == priority)

    # Count total
    count_query = select(func.count(Keyword.id))
    if priority:
        count_query = count_query.where(Keyword.priority == priority)

    result = await db.execute(count_query)
    total = result.scalar()

    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(query.offset(offset).limit(page_size))
    items = result.scalars().all()

    pages = (total + page_size - 1) // page_size

    return KeywordListResponse(
        total=total,
        page=page,
        pages=pages,
        items=[KeywordResponse.from_orm(item) for item in items],
    )


@router.post("", response_model=KeywordResponse)
async def create_keyword(
    create: KeywordCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create keyword."""
    keyword = Keyword(
        id=str(uuid.uuid4()),
        text=create.text,
        priority=create.priority,
    )
    db.add(keyword)
    await db.commit()
    await db.refresh(keyword)

    logger.info("keyword_created", keyword_id=keyword.id, text=create.text)

    return KeywordResponse.from_orm(keyword)


@router.get("/{keyword_id}", response_model=KeywordResponse)
async def get_keyword(keyword_id: str, db: AsyncSession = Depends(get_db)):
    """Get keyword by ID."""
    result = await db.execute(select(Keyword).where(Keyword.id == keyword_id))
    keyword = result.scalar_one_or_none()

    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    return KeywordResponse.from_orm(keyword)


@router.patch("/{keyword_id}", response_model=KeywordResponse)
async def update_keyword(
    keyword_id: str,
    update: KeywordUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update keyword."""
    result = await db.execute(select(Keyword).where(Keyword.id == keyword_id))
    keyword = result.scalar_one_or_none()

    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    for field, value in update.dict(exclude_unset=True).items():
        setattr(keyword, field, value)

    await db.commit()
    await db.refresh(keyword)

    return KeywordResponse.from_orm(keyword)


@router.delete("/{keyword_id}")
async def delete_keyword(keyword_id: str, db: AsyncSession = Depends(get_db)):
    """Delete keyword."""
    result = await db.execute(select(Keyword).where(Keyword.id == keyword_id))
    keyword = result.scalar_one_or_none()

    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    await db.delete(keyword)
    await db.commit()

    return {"status": "deleted"}
