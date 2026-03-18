import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_share_intel_and_discuss(client: AsyncClient):
    resp = await client.post("/api/v1/collaboration/shares", json={
        "title": "New Ransomware Variant", "threat_type": "ransomware", "severity": "critical",
        "shared_by": "analyst-1", "description": "Detected a new ransomware strain",
    }, headers=HEADERS)
    assert resp.status_code == 201
    share = resp.json()
    assert share["ledger_tx_id"] is not None

    resp = await client.post(f"/api/v1/collaboration/shares/{share['id']}/upvote", headers=HEADERS)
    assert resp.json()["upvotes"] == 1

    resp = await client.post(f"/api/v1/collaboration/shares/{share['id']}/discussions", json={
        "author": "analyst-2", "content": "We saw similar patterns last week"
    }, headers=HEADERS)
    assert resp.status_code == 201

    resp = await client.get(f"/api/v1/collaboration/shares/{share['id']}/discussions", headers=HEADERS)
    assert len(resp.json()) == 1


@pytest.mark.asyncio
async def test_list_shares(client: AsyncClient):
    await client.post("/api/v1/collaboration/shares", json={
        "title": "Phishing Campaign", "threat_type": "phishing", "shared_by": "team-a"
    }, headers=HEADERS)
    resp = await client.get("/api/v1/collaboration/shares", headers=HEADERS)
    assert len(resp.json()) >= 1
