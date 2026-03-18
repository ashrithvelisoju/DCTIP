import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_ingest_and_list_threats(client: AsyncClient):
    payload = {
        "source_ip": "10.0.0.1",
        "event_type": "malware",
        "severity": "high",
    }
    resp = await client.post("/api/v1/threats/ingest", json=payload, headers=HEADERS)
    assert resp.status_code == 201
    data = resp.json()
    assert data["source_ip"] == "10.0.0.1"
    assert data["event_type"] == "malware"
    assert 0 <= data["risk_score"] <= 1

    resp = await client.get("/api/v1/threats", headers=HEADERS)
    assert resp.status_code == 200
    threats = resp.json()
    assert len(threats) >= 1


@pytest.mark.asyncio
async def test_get_threat_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/threats/nonexistent", headers=HEADERS)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_ingest_creates_incident(client: AsyncClient):
    payload = {"source_ip": "10.0.0.2", "event_type": "phishing", "severity": "medium"}
    await client.post("/api/v1/threats/ingest", json=payload, headers=HEADERS)

    resp = await client.get("/api/v1/incidents", headers=HEADERS)
    assert resp.status_code == 200
    incidents = resp.json()
    assert len(incidents) >= 1
    assert incidents[0]["status"] in ("open", "responded")


@pytest.mark.asyncio
async def test_update_incident(client: AsyncClient):
    payload = {"source_ip": "10.0.0.3", "event_type": "ddos", "severity": "critical"}
    await client.post("/api/v1/threats/ingest", json=payload, headers=HEADERS)

    resp = await client.get("/api/v1/incidents", headers=HEADERS)
    inc_id = resp.json()[0]["id"]

    resp = await client.patch(f"/api/v1/incidents/{inc_id}", json={"status": "closed"}, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "closed"


@pytest.mark.asyncio
async def test_auth_required(client: AsyncClient):
    resp = await client.get("/api/v1/threats")
    assert resp.status_code == 403
