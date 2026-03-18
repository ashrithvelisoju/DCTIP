import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_create_policy(client: AsyncClient):
    resp = await client.post(
        "/api/v1/responses/policies",
        json={"name": "block-malware", "event_type_match": "malware", "min_risk_score": 0.5, "action": "block_ip"},
        headers=HEADERS,
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "block-malware"


@pytest.mark.asyncio
async def test_policy_triggers_action_on_ingest(client: AsyncClient):
    await client.post(
        "/api/v1/responses/policies",
        json={"name": "auto-block", "event_type_match": "*", "min_risk_score": 0.3, "action": "block_ip"},
        headers=HEADERS,
    )

    await client.post(
        "/api/v1/threats/ingest",
        json={"source_ip": "10.99.99.99", "event_type": "ransomware", "severity": "critical"},
        headers=HEADERS,
    )

    resp = await client.get("/api/v1/responses/actions", headers=HEADERS)
    actions = resp.json()
    assert len(actions) >= 1
    assert actions[0]["action_type"] == "block_ip"
    assert actions[0]["ledger_tx_id"] is not None


@pytest.mark.asyncio
async def test_dry_run_policy(client: AsyncClient):
    await client.post(
        "/api/v1/responses/policies",
        json={"name": "dry-test", "event_type_match": "*", "min_risk_score": 0.1, "action": "quarantine", "dry_run": True},
        headers=HEADERS,
    )

    await client.post(
        "/api/v1/threats/ingest",
        json={"source_ip": "10.0.0.50", "event_type": "brute_force", "severity": "high"},
        headers=HEADERS,
    )

    resp = await client.get("/api/v1/responses/actions", headers=HEADERS)
    actions = resp.json()
    dry_runs = [a for a in actions if a["dry_run"]]
    assert len(dry_runs) >= 1
    assert dry_runs[0]["status"] == "dry_run"
