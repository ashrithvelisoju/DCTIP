import pytest
from httpx import AsyncClient

from tests.conftest import HEADERS


@pytest.mark.asyncio
async def test_compliance_policy_crud(client: AsyncClient):
    resp = await client.post("/api/v1/compliance/policies", json={
        "framework": "GDPR", "requirement": "Data minimization", "status": "met", "score": 1.0,
    }, headers=HEADERS)
    assert resp.status_code == 201
    cp = resp.json()
    assert cp["framework"] == "GDPR"

    resp = await client.post("/api/v1/compliance/policies", json={
        "framework": "GDPR", "requirement": "Consent management", "status": "partial", "score": 0.5,
    }, headers=HEADERS)
    assert resp.status_code == 201

    resp = await client.post("/api/v1/compliance/policies", json={
        "framework": "HIPAA", "requirement": "ePHI encryption", "status": "not_met", "score": 0.0,
    }, headers=HEADERS)
    assert resp.status_code == 201

    resp = await client.get("/api/v1/compliance/policies", headers=HEADERS)
    assert len(resp.json()) >= 3


@pytest.mark.asyncio
async def test_compliance_summary(client: AsyncClient):
    await client.post("/api/v1/compliance/policies", json={
        "framework": "SOC2", "requirement": "Access controls", "status": "met", "score": 1.0
    }, headers=HEADERS)
    await client.post("/api/v1/compliance/policies", json={
        "framework": "SOC2", "requirement": "Audit logging", "status": "met", "score": 1.0
    }, headers=HEADERS)

    resp = await client.get("/api/v1/compliance/summary", headers=HEADERS)
    assert resp.status_code == 200
    summary = resp.json()
    assert len(summary) >= 1
    soc2 = [s for s in summary if s["framework"] == "SOC2"]
    assert len(soc2) == 1
    assert soc2[0]["compliance_percentage"] == 100.0


@pytest.mark.asyncio
async def test_compliance_events(client: AsyncClient):
    resp = await client.post("/api/v1/compliance/policies", json={
        "framework": "CCPA", "requirement": "Right to deletion", "status": "not_met"
    }, headers=HEADERS)
    policy_id = resp.json()["id"]

    resp = await client.post("/api/v1/compliance/events", json={
        "policy_id": policy_id, "event_type": "check", "details": "Automated check failed"
    }, headers=HEADERS)
    assert resp.status_code == 201

    resp = await client.get(f"/api/v1/compliance/events?policy_id={policy_id}", headers=HEADERS)
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_update_compliance_policy(client: AsyncClient):
    resp = await client.post("/api/v1/compliance/policies", json={
        "framework": "ISO27001", "requirement": "Risk assessment"
    }, headers=HEADERS)
    pid = resp.json()["id"]

    resp = await client.patch(f"/api/v1/compliance/policies/{pid}", json={
        "status": "met", "score": 1.0, "evidence": "Annual risk assessment completed"
    }, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "met"
    assert resp.json()["last_checked"] is not None
