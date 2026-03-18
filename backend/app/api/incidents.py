from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.threat import IncidentOut, IncidentUpdate
from app.services import threat_service

router = APIRouter(prefix="/incidents", dependencies=[Depends(verify_api_key)])


@router.get("", response_model=list[IncidentOut])
async def list_incidents(
    status: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await threat_service.list_incidents(db, status=status, limit=limit, offset=offset)


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(incident_id: str, db: AsyncSession = Depends(get_db)):
    incident = await threat_service.get_incident(db, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.patch("/{incident_id}", response_model=IncidentOut)
async def update_incident(incident_id: str, body: IncidentUpdate, db: AsyncSession = Depends(get_db)):
    incident = await threat_service.update_incident(
        db, incident_id, status=body.status, response_action=body.response_action
    )
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident
