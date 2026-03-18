from __future__ import annotations

import time
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.edge import EdgeNode
from app.models.federated import FLRound, ModelVersion
from app.models.ledger import LedgerEvent
from app.models.response import ResponsePolicy
from app.models.threat import Incident, ThreatEvent

_start_time = time.time()


async def get_system_health(db: AsyncSession) -> dict:
    total_threats = (await db.execute(select(func.count(ThreatEvent.id)))).scalar() or 0
    total_incidents = (await db.execute(select(func.count(Incident.id)))).scalar() or 0
    total_rounds = (await db.execute(select(func.count(FLRound.id)))).scalar() or 0
    total_ledger = (await db.execute(select(func.count(LedgerEvent.id)))).scalar() or 0
    active_edges = (await db.execute(
        select(func.count(EdgeNode.id)).where(EdgeNode.status == "online")
    )).scalar() or 0
    active_alerts = (await db.execute(
        select(func.count(Alert.id)).where(Alert.status == "active")
    )).scalar() or 0
    active_policies = (await db.execute(
        select(func.count(ResponsePolicy.id)).where(ResponsePolicy.enabled == True)  # noqa: E712
    )).scalar() or 0

    latest_model_result = await db.execute(
        select(ModelVersion.version).where(ModelVersion.is_active == True).limit(1)  # noqa: E712
    )
    latest_model = latest_model_result.scalar_one_or_none()

    db_ok = True
    try:
        await db.execute(select(func.count(ThreatEvent.id)))
    except Exception:
        db_ok = False

    return {
        "status": "healthy",
        "uptime_seconds": round(time.time() - _start_time, 2),
        "database_ok": db_ok,
        "total_threats": total_threats,
        "total_incidents": total_incidents,
        "total_fl_rounds": total_rounds,
        "total_ledger_events": total_ledger,
        "active_edge_nodes": active_edges,
        "active_alerts": active_alerts,
        "active_policies": active_policies,
        "latest_model_version": latest_model,
        "timestamp": datetime.now(timezone.utc),
    }
