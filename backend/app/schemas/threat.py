from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ThreatIngest(BaseModel):
    source_ip: str
    dest_ip: str | None = None
    event_type: str
    severity: str = "medium"
    raw_payload: str | None = None
    metadata: dict | None = None


class ThreatOut(BaseModel):
    id: str
    source_ip: str
    dest_ip: str | None
    event_type: str
    severity: str
    risk_score: float
    mitre_tactic: str | None
    mitre_technique: str | None
    detected_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class HeatmapBucket(BaseModel):
    event_type: str
    severity: str
    count: int


class MitreSummary(BaseModel):
    technique: str
    tactic: str
    count: int


class IncidentOut(BaseModel):
    id: str
    threat_event_id: str
    title: str
    description: str | None
    severity: str
    status: str
    risk_score: float
    response_action: str | None
    ledger_tx_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class IncidentUpdate(BaseModel):
    status: str | None = None
    response_action: str | None = None
