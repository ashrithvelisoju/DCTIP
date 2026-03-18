import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_default_tiers_created(client: AsyncClient):
    resp = await client.get("/api/v1/responses/tiers", headers=HEADERS)
    assert resp.status_code == 200
    tiers = resp.json()
    assert len(tiers) == 3
    assert tiers[0]["tier_level"] == 1
    assert tiers[1]["tier_level"] == 2
    assert tiers[2]["tier_level"] == 3


@pytest.mark.asyncio
async def test_update_tier(client: AsyncClient):
    await client.get("/api/v1/responses/tiers", headers=HEADERS)

    resp = await client.put("/api/v1/responses/tiers/2", json={
        "name": "Custom Tier 2", "requires_approval": False, "response_delay_seconds": 10
    }, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Custom Tier 2"
    assert resp.json()["requires_approval"] is False
    assert resp.json()["response_delay_seconds"] == 10


@pytest.mark.asyncio
async def test_tiered_response_on_ingest(client: AsyncClient):
    await client.get("/api/v1/responses/tiers", headers=HEADERS)

    await client.post("/api/v1/responses/policies", json={
        "name": "tier-test-pol", "event_type_match": "*", "min_risk_score": 0.3, "action": "block_ip"
    }, headers=HEADERS)

    await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.99", "event_type": "ransomware", "severity": "critical"
    }, headers=HEADERS)

    resp = await client.get("/api/v1/responses/actions", headers=HEADERS)
    actions = resp.json()
    assert len(actions) >= 1
    assert actions[0]["tier_level"] is not None
    assert actions[0]["confidence"] is not None
