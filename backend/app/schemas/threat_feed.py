from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ThreatFeedCreate(BaseModel):
    name: str
    url: str
    feed_type: str = "stix"
    enabled: bool = True


class ThreatFeedOut(BaseModel):
    id: str
    name: str
    url: str
    feed_type: str
    enabled: bool
    last_synced: datetime | None
    ioc_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class IOCCreate(BaseModel):
    ioc_type: str
    value: str
    threat_type: str | None = None
    severity: str = "medium"
    source: str | None = None
    feed_id: str | None = None


class IOCOut(BaseModel):
    id: str
    ioc_type: str
    value: str
    threat_type: str | None
    severity: str
    source: str | None
    feed_id: str | None
    active: bool
    first_seen: datetime
    last_seen: datetime
    created_at: datetime

    model_config = {"from_attributes": True}
