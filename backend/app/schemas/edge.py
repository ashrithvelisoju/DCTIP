from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class EdgeNodeCreate(BaseModel):
    name: str
    location: str | None = None
    node_type: str = "iot_gateway"
    ip_address: str | None = None


class EdgeNodeOut(BaseModel):
    id: str
    name: str
    location: str | None
    node_type: str
    status: str
    ip_address: str | None
    cpu_usage: float
    memory_usage: float
    threats_detected: int
    last_heartbeat: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class EdgeHeartbeat(BaseModel):
    cpu_usage: float = 0.0
    memory_usage: float = 0.0


class EdgeDetectionCreate(BaseModel):
    edge_node_id: str
    event_type: str
    severity: str = "medium"
    source_ip: str | None = None
    details: str | None = None


class EdgeDetectionOut(BaseModel):
    id: str
    edge_node_id: str
    event_type: str
    severity: str
    risk_score: float
    source_ip: str | None
    details: str | None
    forwarded_to_central: bool
    detected_at: datetime

    model_config = {"from_attributes": True}
