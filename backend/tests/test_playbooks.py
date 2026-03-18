import json
import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_playbook_crud(client: AsyncClient):
    steps = json.dumps([
        {"action": "isolate_host", "description": "Isolate infected host"},
        {"action": "terminate_process", "description": "Kill suspicious processes"},
        {"action": "alert_team", "description": "Notify SOC team"},
    ])
    resp = await client.post("/api/v1/responses/playbooks", json={
        "name": "Ransomware Response", "trigger_threat_type": "ransomware",
        "trigger_min_confidence": 0.95, "steps_json": steps,
    }, headers=HEADERS)
    assert resp.status_code == 201
    pb = resp.json()
    assert pb["name"] == "Ransomware Response"

    resp = await client.get("/api/v1/responses/playbooks", headers=HEADERS)
    assert len(resp.json()) >= 1

    resp = await client.patch(f"/api/v1/responses/playbooks/{pb['id']}", json={
        "description": "Updated description"
    }, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated description"


@pytest.mark.asyncio
async def test_playbook_execution(client: AsyncClient):
    steps = json.dumps([
        {"action": "block_ip", "description": "Block source IP"},
        {"action": "create_ticket", "description": "Create SOC ticket"},
    ])
    resp = await client.post("/api/v1/responses/playbooks", json={
        "name": "Exec Test PB", "steps_json": steps,
    }, headers=HEADERS)
    pb_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/responses/playbooks/{pb_id}/execute", headers=HEADERS)
    assert resp.status_code == 201
    execution = resp.json()
    assert execution["status"] == "completed"
    assert execution["steps_completed"] == 2
    assert execution["ledger_tx_id"] is not None

    resp = await client.get("/api/v1/responses/playbooks/executions", headers=HEADERS)
    assert len(resp.json()) >= 1

    resp = await client.get("/api/v1/responses/playbooks", headers=HEADERS)
    pb = [p for p in resp.json() if p["id"] == pb_id][0]
    assert pb["times_triggered"] >= 1


@pytest.mark.asyncio
async def test_playbook_delete(client: AsyncClient):
    resp = await client.post("/api/v1/responses/playbooks", json={
        "name": "Delete Me PB", "steps_json": "[]",
    }, headers=HEADERS)
    pb_id = resp.json()["id"]

    resp = await client.delete(f"/api/v1/responses/playbooks/{pb_id}", headers=HEADERS)
    assert resp.status_code == 204
