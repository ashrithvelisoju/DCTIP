from __future__ import annotations

import json
import random
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.models.threat import Incident, ThreatEvent
from app.schemas.threat import ThreatIngest


async def ingest_threat(db: AsyncSession, payload: ThreatIngest) -> ThreatEvent:
    risk_score = _compute_risk_score(payload)
    mitre = _map_mitre(payload.event_type)

    event = ThreatEvent(
        source_ip=payload.source_ip,
        dest_ip=payload.dest_ip,
        event_type=payload.event_type,
        severity=payload.severity,
        risk_score=risk_score,
        raw_payload=payload.raw_payload,
        metadata_json=json.dumps(payload.metadata) if payload.metadata else None,
        mitre_tactic=mitre[0],
        mitre_technique=mitre[1],
    )
    db.add(event)
    await db.flush()

    incident = Incident(
        threat_event_id=event.id,
        title=f"{payload.event_type} from {payload.source_ip}",
        description=f"Auto-generated incident for {payload.event_type} event",
        severity=payload.severity,
        risk_score=risk_score,
    )
    db.add(incident)

    alert = Alert(
        incident_id=incident.id,
        title=f"[{payload.severity.upper()}] {payload.event_type}",
        message=f"Threat detected from {payload.source_ip} (score {risk_score:.2f})",
        severity=payload.severity,
    )
    db.add(alert)

    await db.commit()
    await db.refresh(event)
    return event


async def list_threats(
    db: AsyncSession,
    event_type: str | None = None,
    severity: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ThreatEvent]:
    stmt = select(ThreatEvent).order_by(ThreatEvent.created_at.desc())
    if event_type:
        stmt = stmt.where(ThreatEvent.event_type == event_type)
    if severity:
        stmt = stmt.where(ThreatEvent.severity == severity)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_threat(db: AsyncSession, threat_id: str) -> ThreatEvent | None:
    return await db.get(ThreatEvent, threat_id)


async def list_incidents(
    db: AsyncSession,
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Incident]:
    stmt = select(Incident).order_by(Incident.created_at.desc())
    if status:
        stmt = stmt.where(Incident.status == status)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_incident(db: AsyncSession, incident_id: str) -> Incident | None:
    return await db.get(Incident, incident_id)


async def update_incident(
    db: AsyncSession, incident_id: str, status: str | None = None, response_action: str | None = None
) -> Incident | None:
    incident = await db.get(Incident, incident_id)
    if incident is None:
        return None
    if status:
        incident.status = status
    if response_action:
        incident.response_action = response_action
    incident.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(incident)
    return incident


async def get_heatmap(db: AsyncSession) -> list[dict]:
    result = await db.execute(select(ThreatEvent))
    events = list(result.scalars().all())
    buckets: dict[tuple[str, str], int] = {}
    for e in events:
        key = (e.event_type, e.severity)
        buckets[key] = buckets.get(key, 0) + 1
    return [{"event_type": k[0], "severity": k[1], "count": v} for k, v in buckets.items()]


async def get_mitre_summary(db: AsyncSession) -> list[dict]:
    result = await db.execute(
        select(ThreatEvent).where(ThreatEvent.mitre_technique.isnot(None))
    )
    events = list(result.scalars().all())
    counts: dict[tuple[str, str], int] = {}
    for e in events:
        key = (e.mitre_technique or "", e.mitre_tactic or "")
        counts[key] = counts.get(key, 0) + 1
    return [{"technique": k[0], "tactic": k[1], "count": v} for k, v in counts.items()]


_MITRE_MAP = {
    "malware": ("Execution", "T1204 - User Execution"),
    "ransomware": ("Impact", "T1486 - Data Encrypted for Impact"),
    "phishing": ("Initial Access", "T1566 - Phishing"),
    "brute_force": ("Credential Access", "T1110 - Brute Force"),
    "ddos": ("Impact", "T1498 - Network Denial of Service"),
    "anomaly": ("Discovery", "T1046 - Network Service Discovery"),
    "port_scan": ("Reconnaissance", "T1595 - Active Scanning"),
    "c2": ("Command and Control", "T1071 - Application Layer Protocol"),
    "data_exfiltration": ("Exfiltration", "T1041 - Exfiltration Over C2 Channel"),
    "privilege_escalation": ("Privilege Escalation", "T1068 - Exploitation for Privilege Escalation"),
}


def _map_mitre(event_type: str) -> tuple[str | None, str | None]:
    entry = _MITRE_MAP.get(event_type.lower())
    if entry:
        return entry
    return (None, None)


_SEVERITY_WEIGHTS = {"critical": 0.9, "high": 0.7, "medium": 0.5, "low": 0.2, "info": 0.05}
_TYPE_WEIGHTS = {
    "malware": 0.85,
    "ransomware": 0.95,
    "phishing": 0.6,
    "brute_force": 0.7,
    "ddos": 0.8,
    "anomaly": 0.5,
    "port_scan": 0.4,
}


def _compute_risk_score(payload: ThreatIngest) -> float:
    base = _SEVERITY_WEIGHTS.get(payload.severity.lower(), 0.5)
    type_w = _TYPE_WEIGHTS.get(payload.event_type.lower(), 0.5)
    noise = random.uniform(-0.05, 0.05)
    return round(min(max((base * 0.5 + type_w * 0.5) + noise, 0.0), 1.0), 4)
