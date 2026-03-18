from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.alert import AlertOut, AlertUpdate
from app.services import alert_service

router = APIRouter(prefix="/alerts", dependencies=[Depends(verify_api_key)])


@router.get("", response_model=list[AlertOut])
async def list_alerts(
    status: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.list_alerts(db, status=status, limit=limit, offset=offset)


@router.patch("/{alert_id}", response_model=AlertOut)
async def update_alert(alert_id: str, body: AlertUpdate, db: AsyncSession = Depends(get_db)):
    alert = await alert_service.update_alert(db, alert_id, status=body.status)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
