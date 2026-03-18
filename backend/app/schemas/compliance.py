from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class CompliancePolicyCreate(BaseModel):
    framework: str
    requirement: str
    description: str | None = None
    status: str = "not_met"
    evidence: str | None = None
    score: float = 0.0


class CompliancePolicyOut(BaseModel):
    id: str
    framework: str
    requirement: str
    description: str | None
    status: str
    evidence: str | None
    score: float
    last_checked: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class CompliancePolicyUpdate(BaseModel):
    status: str | None = None
    evidence: str | None = None
    score: float | None = None


class ComplianceEventCreate(BaseModel):
    policy_id: str
    event_type: str
    details: str | None = None


class ComplianceEventOut(BaseModel):
    id: str
    policy_id: str
    event_type: str
    details: str | None
    recorded_at: datetime

    model_config = {"from_attributes": True}


class ComplianceSummaryOut(BaseModel):
    framework: str
    total_policies: int
    met: int
    partial: int
    not_met: int
    compliance_percentage: float
