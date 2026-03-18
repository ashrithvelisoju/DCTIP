import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_get_default_privacy(client: AsyncClient):
    resp = await client.get("/api/v1/fl/privacy", headers=HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["epsilon"] == 1.0
    assert data["secure_aggregation"] is True


@pytest.mark.asyncio
async def test_update_privacy(client: AsyncClient):
    resp = await client.patch("/api/v1/fl/privacy", json={
        "epsilon": 0.5, "noise_multiplier": 2.0, "secure_aggregation": False
    }, headers=HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["epsilon"] == 0.5
    assert data["noise_multiplier"] == 2.0
    assert data["secure_aggregation"] is False


@pytest.mark.asyncio
async def test_node_reputation_after_round(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "rep-node"}, headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)

    resp = await client.get("/api/v1/fl/nodes", headers=HEADERS)
    node = [n for n in resp.json() if n["name"] == "rep-node"][0]
    assert node["rounds_participated"] >= 1
    assert node["contribution_points"] > 0
    assert 0 < node["reputation_score"] <= 1


@pytest.mark.asyncio
async def test_policy_update_and_delete(client: AsyncClient):
    resp = await client.post("/api/v1/responses/policies", json={
        "name": "edit-test", "event_type_match": "*", "min_risk_score": 0.5, "action": "notify"
    }, headers=HEADERS)
    pid = resp.json()["id"]

    resp = await client.patch(f"/api/v1/responses/policies/{pid}", json={"action": "escalate", "dry_run": True}, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["action"] == "escalate"
    assert resp.json()["dry_run"] is True

    resp = await client.delete(f"/api/v1/responses/policies/{pid}", headers=HEADERS)
    assert resp.status_code == 204
