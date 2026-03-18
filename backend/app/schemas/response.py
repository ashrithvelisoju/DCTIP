from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class PolicyCreate(BaseModel):
    name: str
    description: str | None = None
    event_type_match: str
    min_risk_score: float = 0.7
    action: str
    enabled: bool = True
    dry_run: bool = False


class PolicyOut(BaseModel):
    id: str
    name: str
    description: str | None
    event_type_match: str
    min_risk_score: float
    action: str
    enabled: bool
    dry_run: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PolicyUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    event_type_match: str | None = None
    min_risk_score: float | None = None
    action: str | None = None
    enabled: bool | None = None
    dry_run: bool | None = None


class ActionOut(BaseModel):
    id: str
    incident_id: str
    policy_id: str
    action_type: str
    target: str
    status: str
    dry_run: bool
    tier_level: int | None
    confidence: float | None
    details_json: str | None
    ledger_tx_id: str | None
    executed_at: datetime

    model_config = {"from_attributes": True}


class TierOut(BaseModel):
    id: str
    tier_level: int
    name: str
    min_confidence: float
    max_confidence: float
    actions_json: str
    requires_approval: bool
    auto_execute: bool
    response_delay_seconds: int
    created_at: datetime

    model_config = {"from_attributes": True}


class TierUpdate(BaseModel):
    name: str | None = None
    min_confidence: float | None = None
    max_confidence: float | None = None
    actions_json: str | None = None
    requires_approval: bool | None = None
    auto_execute: bool | None = None
    response_delay_seconds: int | None = None


class PlaybookCreate(BaseModel):
    name: str
    description: str | None = None
    trigger_threat_type: str = "*"
    trigger_min_confidence: float = 0.9
    steps_json: str = "[]"
    enabled: bool = True


class PlaybookOut(BaseModel):
    id: str
    name: str
    description: str | None
    trigger_threat_type: str
    trigger_min_confidence: float
    steps_json: str
    enabled: bool
    times_triggered: int
    last_triggered: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PlaybookUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    trigger_threat_type: str | None = None
    trigger_min_confidence: float | None = None
    steps_json: str | None = None
    enabled: bool | None = None


class PlaybookExecutionOut(BaseModel):
    id: str
    playbook_id: str
    incident_id: str | None
    steps_completed: int
    total_steps: int
    status: str
    results_json: str | None
    ledger_tx_id: str | None
    started_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
