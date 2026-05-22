"""Database seeding script for initial data."""

import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session_factory, init_db
from app.models import BrandSettings, Keyword, Priority
from app.services.claude_service import DEFAULT_SYSTEM_PROMPT

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

settings = get_settings()

# Predefined keywords
HIGH_PRIORITY_KEYWORDS = [
    "visceral fat",
    "metabolic age",
    "body composition",
    "DEXA scan alternative",
    "body scanner home",
    "muscle mass",
    "insulin resistance",
]

MEDIUM_PRIORITY_KEYWORDS = [
    "ectopic fat",
    "inflammation markers",
    "body fat percentage",
    "how to reduce visceral fat",
    "improve metabolic health",
    "body recomposition",
    "lean mass tracking",
    "GLP-1 and body fat",
    "metabolic risk",
    "bioimpedance accuracy",
]

LOW_PRIORITY_KEYWORDS = [
    "waist-to-height ratio",
    "obesity biomarkers",
    "cellular health score",
    "biological age",
    "fat-free mass index",
    "InBody vs DEXA",
    "Withings body scan",
    "home health monitoring",
    "weight loss plateau",
    "visceral fat reduction",
    "type 2 diabetes risk",
    "basal metabolic rate",
    "bone density home",
    "smart scale comparison",
]


async def seed_keywords(db: AsyncSession) -> None:
    """Seed keyword database."""
    logger.info("Seeding keywords...")

    keywords_to_seed = [
        (HIGH_PRIORITY_KEYWORDS, Priority.HIGH),
        (MEDIUM_PRIORITY_KEYWORDS, Priority.MEDIUM),
        (LOW_PRIORITY_KEYWORDS, Priority.LOW),
    ]

    for keyword_list, priority in keywords_to_seed:
        for keyword_text in keyword_list:
            # Check if keyword exists
            result = await db.execute(select(Keyword).where(Keyword.text == keyword_text))
            if not result.scalar_one_or_none():
                keyword = Keyword(text=keyword_text, priority=priority)
                db.add(keyword)
                logger.info(f"Added keyword: {keyword_text} ({priority})")

    await db.commit()
    logger.info("Keywords seeded successfully")


async def seed_brand_settings(db: AsyncSession) -> None:
    """Seed brand settings."""
    logger.info("Seeding brand settings...")

    result = await db.execute(select(BrandSettings))
    if not result.scalar_one_or_none():
        brand_settings = BrandSettings(
            system_prompt=DEFAULT_SYSTEM_PROMPT,
            voice_guidelines=(
                "Clinical precision meets warmth. Never fear-based. Never hype. "
                "Short sentences. Active voice. All claims must be data-backed. "
                "Always connect insights to LIGHT's specific biomarkers."
            ),
            forbidden_words=["revolutionary", "game-changing", "miracle", "breakthrough"],
        )
        db.add(brand_settings)
        await db.commit()
        logger.info("Brand settings seeded successfully")
    else:
        logger.info("Brand settings already exist")


async def main() -> None:
    """Run seed script."""
    logger.info("Starting database seeding...")

    try:
        await init_db()
        logger.info("Database initialized")

        async with async_session_factory() as db:
            await seed_keywords(db)
            await seed_brand_settings(db)

        logger.info("Seeding completed successfully")

    except Exception as e:
        logger.error(f"Seeding failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())
