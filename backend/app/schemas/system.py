from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class SystemHealthOut(BaseModel):
    status: str
    uptime_seconds: float
    database_ok: bool
    total_threats: int
    total_incidents: int
    total_fl_rounds: int
    total_ledger_events: int
    active_edge_nodes: int
    active_alerts: int
    active_policies: int
    latest_model_version: str | None
    timestamp: datetime
