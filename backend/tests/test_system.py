import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_system_health(client: AsyncClient):
    resp = await client.get("/api/v1/system/health", headers=HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["database_ok"] is True
    assert data["uptime_seconds"] >= 0
    assert "total_threats" in data
    assert "active_edge_nodes" in data
    assert "latest_model_version" in data
