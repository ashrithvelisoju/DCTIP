from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.threat import HeatmapBucket, IncidentOut, IncidentUpdate, MitreSummary, ThreatIngest, ThreatOut
from app.services import threat_service
from app.services import response_service
from app.services import notification_service

router = APIRouter(prefix="/threats", dependencies=[Depends(verify_api_key)])


@router.post("/ingest", response_model=ThreatOut, status_code=201)
async def ingest_threat(payload: ThreatIngest, db: AsyncSession = Depends(get_db)):
    event = await threat_service.ingest_threat(db, payload)

    incidents = await threat_service.list_incidents(db, limit=1)
    if incidents:
        await response_service.evaluate_and_respond(db, incidents[0])

    try:
        await notification_service.dispatch_alert(
            db, payload.severity, event.id,
            f"[{payload.severity.upper()}] {payload.event_type} from {payload.source_ip}",
        )
    except Exception:
        pass

    return event


@router.get("/heatmap", response_model=list[HeatmapBucket])
async def get_heatmap(db: AsyncSession = Depends(get_db)):
    return await threat_service.get_heatmap(db)


@router.get("/mitre-summary", response_model=list[MitreSummary])
async def get_mitre_summary(db: AsyncSession = Depends(get_db)):
    return await threat_service.get_mitre_summary(db)


@router.get("", response_model=list[ThreatOut])
async def list_threats(
    event_type: str | None = None,
    severity: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await threat_service.list_threats(db, event_type=event_type, severity=severity, limit=limit, offset=offset)


@router.get("/{threat_id}", response_model=ThreatOut)
async def get_threat(threat_id: str, db: AsyncSession = Depends(get_db)):
    event = await threat_service.get_threat(db, threat_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Threat event not found")
    return event
