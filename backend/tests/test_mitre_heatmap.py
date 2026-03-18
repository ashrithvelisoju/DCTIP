import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_mitre_auto_mapping(client: AsyncClient):
    resp = await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.1", "event_type": "ransomware", "severity": "critical"
    }, headers=HEADERS)
    assert resp.status_code == 201
    threat = resp.json()
    assert threat["mitre_tactic"] == "Impact"
    assert "T1486" in threat["mitre_technique"]


@pytest.mark.asyncio
async def test_mitre_mapping_phishing(client: AsyncClient):
    resp = await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.2", "event_type": "phishing", "severity": "medium"
    }, headers=HEADERS)
    threat = resp.json()
    assert threat["mitre_tactic"] == "Initial Access"
    assert "T1566" in threat["mitre_technique"]


@pytest.mark.asyncio
async def test_mitre_summary_endpoint(client: AsyncClient):
    await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.3", "event_type": "brute_force", "severity": "high"
    }, headers=HEADERS)
    await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.4", "event_type": "brute_force", "severity": "high"
    }, headers=HEADERS)

    resp = await client.get("/api/v1/threats/mitre-summary", headers=HEADERS)
    assert resp.status_code == 200
    summary = resp.json()
    assert len(summary) >= 1
    bf = [s for s in summary if "T1110" in s["technique"]]
    assert len(bf) >= 1
    assert bf[0]["count"] >= 2


@pytest.mark.asyncio
async def test_heatmap_endpoint(client: AsyncClient):
    await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.5", "event_type": "malware", "severity": "high"
    }, headers=HEADERS)
    await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.6", "event_type": "ddos", "severity": "critical"
    }, headers=HEADERS)

    resp = await client.get("/api/v1/threats/heatmap", headers=HEADERS)
    assert resp.status_code == 200
    heatmap = resp.json()
    assert len(heatmap) >= 2
    assert all("event_type" in h and "severity" in h and "count" in h for h in heatmap)


@pytest.mark.asyncio
async def test_unknown_event_type_no_mitre(client: AsyncClient):
    resp = await client.post("/api/v1/threats/ingest", json={
        "source_ip": "10.0.0.7", "event_type": "custom_unknown", "severity": "low"
    }, headers=HEADERS)
    threat = resp.json()
    assert threat["mitre_tactic"] is None
    assert threat["mitre_technique"] is None
