"""Tests for Shopify integration."""

import pytest

from app.services import shopify_service


@pytest.mark.asyncio
async def test_shopify_headers():
    """Test Shopify headers generation."""
    headers = await shopify_service.get_base_headers()

    assert "X-Shopify-Access-Token" in headers
    assert "Content-Type" in headers
    assert headers["Content-Type"] == "application/json"


def test_shopify_base_url():
    """Test Shopify base URL generation."""
    url = shopify_service.get_base_url()

    assert "https://" in url
    assert "/admin/api/" in url
    assert "2024-01" in url
