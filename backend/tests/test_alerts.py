import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_alerts_created_on_ingest(client: AsyncClient):
    await client.post(
        "/api/v1/threats/ingest",
        json={"source_ip": "10.0.0.10", "event_type": "anomaly", "severity": "medium"},
        headers=HEADERS,
    )

    resp = await client.get("/api/v1/alerts", headers=HEADERS)
    assert resp.status_code == 200
    alerts = resp.json()
    assert len(alerts) >= 1
    assert alerts[0]["status"] == "active"


@pytest.mark.asyncio
async def test_acknowledge_alert(client: AsyncClient):
    await client.post(
        "/api/v1/threats/ingest",
        json={"source_ip": "10.0.0.11", "event_type": "port_scan", "severity": "low"},
        headers=HEADERS,
    )

    alerts = (await client.get("/api/v1/alerts", headers=HEADERS)).json()
    alert_id = alerts[0]["id"]

    resp = await client.patch(f"/api/v1/alerts/{alert_id}", json={"status": "acknowledged"}, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "acknowledged"
    assert resp.json()["acknowledged_at"] is not None
