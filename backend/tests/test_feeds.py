import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_create_and_sync_feed(client: AsyncClient):
    resp = await client.post("/api/v1/feeds", json={
        "name": "AlienVault OTX", "url": "https://otx.alienvault.com/api/v1", "feed_type": "stix"
    }, headers=HEADERS)
    assert resp.status_code == 201
    feed_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/feeds/{feed_id}/sync", headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["ioc_count"] > 0
    assert resp.json()["last_synced"] is not None


@pytest.mark.asyncio
async def test_create_ioc(client: AsyncClient):
    resp = await client.post("/api/v1/feeds/iocs", json={
        "ioc_type": "ip", "value": "203.0.113.42", "threat_type": "malware", "severity": "high"
    }, headers=HEADERS)
    assert resp.status_code == 201
    assert resp.json()["ioc_type"] == "ip"


@pytest.mark.asyncio
async def test_list_iocs(client: AsyncClient):
    await client.post("/api/v1/feeds/iocs", json={"ioc_type": "domain", "value": "evil.example.com"}, headers=HEADERS)
    resp = await client.get("/api/v1/feeds/iocs/list", headers=HEADERS)
    assert len(resp.json()) >= 1
