from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ChannelCreate(BaseModel):
    name: str
    channel_type: str
    config_json: str = "{}"
    enabled: bool = True
    severity_filter: str = "all"


class ChannelOut(BaseModel):
    id: str
    name: str
    channel_type: str
    config_json: str
    enabled: bool
    severity_filter: str
    last_sent: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChannelUpdate(BaseModel):
    name: str | None = None
    config_json: str | None = None
    enabled: bool | None = None
    severity_filter: str | None = None


class NotificationLogOut(BaseModel):
    id: str
    channel_id: str
    alert_id: str | None
    status: str
    message: str | None
    sent_at: datetime

    model_config = {"from_attributes": True}
