"""Shopify integration service."""

import httpx
from typing import Optional, List
from app.config import settings
import structlog

logger = structlog.get_logger(__name__)

SHOPIFY_API_URL = f"https://{settings.shopify_store_domain}/admin/api/{settings.shopify_api_version}"


async def get_shopify_headers() -> dict:
    """Get Shopify API headers."""
    return {
        "X-Shopify-Access-Token": settings.shopify_access_token,
        "Content-Type": "application/json",
    }


async def get_blogs() -> List[dict]:
    """Fetch available blogs from Shopify."""
    try:
        headers = await get_shopify_headers()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SHOPIFY_API_URL}/blogs.json",
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("blogs", [])
    except Exception as e:
        logger.error("shopify_get_blogs_failed", error=str(e))
        return []


async def publish_article(
    blog_id: str,
    title: str,
    body: str,
    tags: Optional[List[str]] = None,
    publish_now: bool = True,
) -> dict:
    """Publish article to Shopify."""
    try:
        headers = await get_shopify_headers()

        article_data = {
            "article": {
                "title": title,
                "body_html": body,
                "published": publish_now,
            }
        }

        if tags:
            article_data["article"]["tags"] = ",".join(tags)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{SHOPIFY_API_URL}/blogs/{blog_id}/articles.json",
                headers=headers,
                json=article_data,
            )
            response.raise_for_status()
            data = response.json()
            article = data.get("article", {})

            logger.info(
                "shopify_article_published",
                article_id=article.get("id"),
                blog_id=blog_id,
            )

            return {
                "shopify_article_id": str(article.get("id")),
                "shopify_url": article.get("url"),
                "published_at": article.get("published_at"),
            }
    except Exception as e:
        logger.error("shopify_publish_failed", error=str(e), blog_id=blog_id)
        raise


async def unpublish_article(blog_id: str, article_id: str) -> bool:
    """Unpublish article from Shopify."""
    try:
        headers = await get_shopify_headers()

        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{SHOPIFY_API_URL}/blogs/{blog_id}/articles/{article_id}.json",
                headers=headers,
                json={"article": {"published": False}},
            )
            response.raise_for_status()
            logger.info(
                "shopify_article_unpublished",
                article_id=article_id,
                blog_id=blog_id,
            )
            return True
    except Exception as e:
        logger.error(
            "shopify_unpublish_failed",
            error=str(e),
            article_id=article_id,
            blog_id=blog_id,
        )
        return False
