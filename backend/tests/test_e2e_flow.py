"""End-to-end smoke test: ingest -> detect -> respond -> audit verify."""

import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_full_flow(client: AsyncClient):
    # 1. Register FL nodes
    await client.post("/api/v1/fl/nodes/register", json={"name": "hospital-node", "organization": "HealthCorp"}, headers=HEADERS)
    await client.post("/api/v1/fl/nodes/register", json={"name": "bank-node", "organization": "FinanceCorp"}, headers=HEADERS)

    # 2. Run a federated learning round
    round_resp = await client.post("/api/v1/fl/rounds/start", headers=HEADERS)
    assert round_resp.status_code == 201
    fl_round = round_resp.json()
    assert fl_round["status"] == "completed"
    assert fl_round["participants"] == 2

    # 3. Create response policies
    await client.post("/api/v1/responses/policies", json={
        "name": "e2e-block", "event_type_match": "*", "min_risk_score": 0.3, "action": "block_ip",
    }, headers=HEADERS)
    await client.post("/api/v1/responses/policies", json={
        "name": "e2e-escalate", "event_type_match": "ransomware", "min_risk_score": 0.5, "action": "escalate",
    }, headers=HEADERS)
    await client.post("/api/v1/responses/policies", json={
        "name": "e2e-notify", "event_type_match": "*", "min_risk_score": 0.1, "action": "notify", "dry_run": True,
    }, headers=HEADERS)

    # 4. Ingest a critical ransomware threat
    ingest_resp = await client.post("/api/v1/threats/ingest", json={
        "source_ip": "203.0.113.42", "event_type": "ransomware", "severity": "critical",
    }, headers=HEADERS)
    assert ingest_resp.status_code == 201
    threat = ingest_resp.json()
    assert threat["risk_score"] > 0.5

    # 5. Verify incident was created and responded to
    incidents = (await client.get("/api/v1/incidents", headers=HEADERS)).json()
    matching = [i for i in incidents if i["threat_event_id"] == threat["id"]]
    assert len(matching) == 1
    incident = matching[0]
    assert incident["status"] == "responded"
    assert incident["ledger_tx_id"] is not None

    # 6. Verify response actions were executed
    actions = (await client.get("/api/v1/responses/actions", headers=HEADERS)).json()
    assert len(actions) >= 2

    # 7. Verify alerts were created
    alerts = (await client.get("/api/v1/alerts", headers=HEADERS)).json()
    assert len(alerts) >= 1

    # 8. Verify ledger chain integrity
    verify_resp = await client.get("/api/v1/ledger/verify", headers=HEADERS)
    assert verify_resp.status_code == 200
    verify = verify_resp.json()
    assert verify["valid"] is True
    assert verify["checked_blocks"] >= 2

    # 9. Verify individual ledger event
    events = (await client.get("/api/v1/ledger/events", headers=HEADERS)).json()
    assert len(events) >= 2
    single_verify = (await client.get(f"/api/v1/ledger/verify/{events[0]['id']}", headers=HEADERS)).json()
    assert single_verify["valid"] is True
