from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: str
    incident_id: str | None
    title: str
    message: str | None
    severity: str
    status: str
    created_at: datetime
    acknowledged_at: datetime | None

    model_config = {"from_attributes": True}


class AlertUpdate(BaseModel):
    status: str
