from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class NodeRegister(BaseModel):
    name: str
    organization: str | None = None


class NodeOut(BaseModel):
    id: str
    name: str
    organization: str | None
    status: str
    reputation_score: float
    contribution_points: int
    rounds_participated: int
    last_seen: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class RoundOut(BaseModel):
    id: str
    round_number: int
    status: str
    participants: int
    accuracy: float | None
    loss: float | None
    model_version: str | None
    ledger_tx_id: str | None
    started_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class ModelVersionOut(BaseModel):
    id: str
    version: str
    round_id: str
    accuracy: float | None
    loss: float | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PrivacySettingsOut(BaseModel):
    id: str
    epsilon: float
    delta: float
    noise_multiplier: float
    max_grad_norm: float
    secure_aggregation: bool
    min_participants: int
    share_model_updates: bool
    share_performance_metrics: bool
    updated_at: datetime

    model_config = {"from_attributes": True}


class PrivacySettingsUpdate(BaseModel):
    epsilon: float | None = None
    delta: float | None = None
    noise_multiplier: float | None = None
    max_grad_norm: float | None = None
    secure_aggregation: bool | None = None
    min_participants: int | None = None
    share_model_updates: bool | None = None
    share_performance_metrics: bool | None = None
