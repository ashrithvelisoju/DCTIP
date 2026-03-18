import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_register_node(client: AsyncClient):
    resp = await client.post(
        "/api/v1/fl/nodes/register",
        json={"name": "node-alpha", "organization": "AcmeCorp"},
        headers=HEADERS,
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "node-alpha"


@pytest.mark.asyncio
async def test_start_round(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "node-1"}, headers=HEADERS)
    await client.post("/api/v1/fl/nodes/register", json={"name": "node-2"}, headers=HEADERS)

    resp = await client.post("/api/v1/fl/rounds/start", headers=HEADERS)
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "completed"
    assert data["accuracy"] is not None
    assert data["model_version"] is not None


@pytest.mark.asyncio
async def test_list_models(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "n1"}, headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)

    resp = await client.get("/api/v1/fl/models", headers=HEADERS)
    assert resp.status_code == 200
    models = resp.json()
    assert len(models) >= 1
    assert any(m["is_active"] for m in models)
