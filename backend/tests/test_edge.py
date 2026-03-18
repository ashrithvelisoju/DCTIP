import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_create_edge_node(client: AsyncClient):
    resp = await client.post("/api/v1/edge/nodes", json={
        "name": "iot-gateway-1", "node_type": "iot_gateway", "location": "Building A", "ip_address": "192.168.1.10"
    }, headers=HEADERS)
    assert resp.status_code == 201
    assert resp.json()["name"] == "iot-gateway-1"
    assert resp.json()["status"] == "online"


@pytest.mark.asyncio
async def test_edge_heartbeat(client: AsyncClient):
    resp = await client.post("/api/v1/edge/nodes", json={"name": "hb-node"}, headers=HEADERS)
    node_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/edge/nodes/{node_id}/heartbeat", json={"cpu_usage": 0.45, "memory_usage": 0.62}, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["cpu_usage"] == 0.45


@pytest.mark.asyncio
async def test_edge_detection(client: AsyncClient):
    resp = await client.post("/api/v1/edge/nodes", json={"name": "detect-node"}, headers=HEADERS)
    node_id = resp.json()["id"]

    resp = await client.post("/api/v1/edge/detections", json={
        "edge_node_id": node_id, "event_type": "anomaly", "severity": "high", "source_ip": "10.0.0.5"
    }, headers=HEADERS)
    assert resp.status_code == 201
    assert resp.json()["edge_node_id"] == node_id

    resp = await client.get("/api/v1/edge/detections", headers=HEADERS)
    assert len(resp.json()) >= 1
