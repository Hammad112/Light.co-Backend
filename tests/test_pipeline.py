"""Tests for pipeline endpoints."""

import pytest

from app.models import Keyword, Priority, PipelineRun


@pytest.mark.asyncio
async def test_pipeline_status(test_client, auth_headers, test_db_session):
    """Test pipeline status endpoint."""
    response = await test_client.get(
        "/api/pipeline/status",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert "last_run" in data
    assert "next_run" in data
    assert "cron_enabled" in data
    assert "stats" in data


@pytest.mark.asyncio
async def test_trigger_pipeline(test_client, auth_headers):
    """Test manual pipeline trigger."""
    response = await test_client.post(
        "/api/pipeline/run",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Pipeline started"


@pytest.mark.asyncio
async def test_list_runs(test_client, auth_headers):
    """Test listing pipeline runs."""
    response = await test_client.get(
        "/api/pipeline/runs",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "items" in data
