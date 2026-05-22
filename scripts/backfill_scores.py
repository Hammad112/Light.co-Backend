"""Backfill quality/SEO scores for articles created before scoring was added.

Run from the project root:  python scripts/backfill_scores.py
"""

import asyncio
import os
import sys

# Ensure the project root is importable when run as `python scripts/...`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select, update

from app.database import AsyncSessionLocal
from app.models.article import Article
from app.models.brand import BrandSettings
from app.services.quality_service import score_article_quality


async def main() -> None:
    # 1. Read the data we need, then release the DB connection.
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(BrandSettings).where(BrandSettings.id == "default")
        )
        brand = result.scalar_one_or_none()
        brand_voice = (
            brand.brand_voice if brand else "Professional health content writer"
        )

        result = await db.execute(select(Article).where(Article.seo_score.is_(None)))
        rows = [
            (a.id, a.title, a.body, list(a.keywords or []))
            for a in result.scalars().all()
        ]

    print(f"Found {len(rows)} unscored article(s)")
    if not rows:
        return

    # 2. Score each article (no DB connection held during the Claude calls).
    updates = []
    for article_id, title, body, keywords in rows:
        try:
            score = await score_article_quality(
                article_text=body, brand_voice=brand_voice, keywords=keywords
            )
            seo = float(score.get("seo_score") or 0)
            quality = float(score.get("overall") or 0)
            updates.append((article_id, title, seo, quality))
            print(f"  scored  {title[:55]!r:60} SEO={seo}  Quality={quality}")
        except Exception as e:  # noqa: BLE001
            print(f"  FAILED  {title[:55]!r:60} {e}")

    # 3. Persist all scores in one short-lived transaction.
    if updates:
        async with AsyncSessionLocal() as db:
            for article_id, _title, seo, quality in updates:
                await db.execute(
                    update(Article)
                    .where(Article.id == article_id)
                    .values(seo_score=seo, quality_score=quality)
                )
            await db.commit()
        print(f"Saved scores for {len(updates)} article(s)")

    print("done")


if __name__ == "__main__":
    asyncio.run(main())
