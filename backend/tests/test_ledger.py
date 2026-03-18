import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_ledger_events_created_on_round(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "ledger-node"}, headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)

    resp = await client.get("/api/v1/ledger/events", headers=HEADERS)
    assert resp.status_code == 200
    events = resp.json()
    assert len(events) >= 1
    assert events[0]["event_type"] == "fl_round_completed"


@pytest.mark.asyncio
async def test_verify_chain(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "verify-node"}, headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)

    resp = await client.get("/api/v1/ledger/verify", headers=HEADERS)
    assert resp.status_code == 200
    result = resp.json()
    assert result["valid"] is True
    assert result["checked_blocks"] >= 2


@pytest.mark.asyncio
async def test_verify_single_event(client: AsyncClient):
    await client.post("/api/v1/fl/nodes/register", json={"name": "single-node"}, headers=HEADERS)
    await client.post("/api/v1/fl/rounds/start", headers=HEADERS)

    events = (await client.get("/api/v1/ledger/events", headers=HEADERS)).json()
    event_id = events[0]["id"]

    resp = await client.get(f"/api/v1/ledger/verify/{event_id}", headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["valid"] is True
