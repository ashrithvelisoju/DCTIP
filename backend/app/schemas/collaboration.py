from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class IntelShareCreate(BaseModel):
    title: str
    description: str | None = None
    threat_type: str
    severity: str = "medium"
    ioc_type: str | None = None
    ioc_value: str | None = None
    shared_by: str
    organization: str | None = None


class IntelShareOut(BaseModel):
    id: str
    title: str
    description: str | None
    threat_type: str
    severity: str
    ioc_type: str | None
    ioc_value: str | None
    shared_by: str
    organization: str | None
    upvotes: int
    ledger_tx_id: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class DiscussionCreate(BaseModel):
    author: str
    content: str


class DiscussionOut(BaseModel):
    id: str
    intel_share_id: str
    author: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}
