import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_notification_channel_crud(client: AsyncClient):
    resp = await client.post("/api/v1/notifications/channels", json={
        "name": "SOC Slack", "channel_type": "slack",
        "config_json": '{"channel": "#soc-alerts"}', "severity_filter": "critical",
    }, headers=HEADERS)
    assert resp.status_code == 201
    ch = resp.json()
    assert ch["channel_type"] == "slack"

    resp = await client.get("/api/v1/notifications/channels", headers=HEADERS)
    assert len(resp.json()) >= 1

    resp = await client.patch(f"/api/v1/notifications/channels/{ch['id']}", json={
        "severity_filter": "high"
    }, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["severity_filter"] == "high"


@pytest.mark.asyncio
async def test_test_notification(client: AsyncClient):
    resp = await client.post("/api/v1/notifications/channels", json={
        "name": "Test Email", "channel_type": "email", "config_json": '{"to": "admin@test.com"}'
    }, headers=HEADERS)
    ch_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/notifications/test/{ch_id}", headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "sent"


@pytest.mark.asyncio
async def test_notification_logs(client: AsyncClient):
    resp = await client.post("/api/v1/notifications/channels", json={
        "name": "Log Test", "channel_type": "webhook"
    }, headers=HEADERS)
    ch_id = resp.json()["id"]
    await client.post(f"/api/v1/notifications/test/{ch_id}", headers=HEADERS)

    resp = await client.get("/api/v1/notifications/logs", headers=HEADERS)
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_delete_channel(client: AsyncClient):
    resp = await client.post("/api/v1/notifications/channels", json={
        "name": "Del Channel", "channel_type": "pagerduty"
    }, headers=HEADERS)
    ch_id = resp.json()["id"]

    resp = await client.delete(f"/api/v1/notifications/channels/{ch_id}", headers=HEADERS)
    assert resp.status_code == 204
