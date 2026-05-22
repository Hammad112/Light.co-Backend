"""Tests for article generation endpoint."""

import json

import pytest

from app.models import Article


@pytest.mark.asyncio
async def test_generate_article_streaming(test_client, auth_headers):
    """Test article generation with streaming."""
    payload = {
        "keywords": ["visceral fat", "body composition"],
        "article_type": "Educational",
        "audience": "health-conscious consumers",
        "word_count": 1200,
        "internal_links": True,
    }

    response = await test_client.post(
        "/api/generate",
        json=payload,
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream"


@pytest.mark.asyncio
async def test_generate_without_api_key(test_client):
    """Test generation fails without API key."""
    payload = {
        "keywords": ["visceral fat"],
        "article_type": "Educational",
    }

    response = await test_client.post(
        "/api/generate",
        json=payload,
    )

    assert response.status_code == 401
