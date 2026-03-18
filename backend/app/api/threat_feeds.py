from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.threat_feed import IOCCreate, IOCOut, ThreatFeedCreate, ThreatFeedOut
from app.services import threat_feed_service

router = APIRouter(prefix="/feeds", dependencies=[Depends(verify_api_key)])


@router.post("", response_model=ThreatFeedOut, status_code=201)
async def create_feed(body: ThreatFeedCreate, db: AsyncSession = Depends(get_db)):
    return await threat_feed_service.create_feed(db, body.model_dump())


@router.get("", response_model=list[ThreatFeedOut])
async def list_feeds(db: AsyncSession = Depends(get_db)):
    return await threat_feed_service.list_feeds(db)


@router.get("/{feed_id}", response_model=ThreatFeedOut)
async def get_feed(feed_id: str, db: AsyncSession = Depends(get_db)):
    feed = await threat_feed_service.get_feed(db, feed_id)
    if feed is None:
        raise HTTPException(status_code=404, detail="Feed not found")
    return feed


@router.post("/{feed_id}/sync", response_model=ThreatFeedOut)
async def sync_feed(feed_id: str, db: AsyncSession = Depends(get_db)):
    feed = await threat_feed_service.sync_feed(db, feed_id)
    if feed is None:
        raise HTTPException(status_code=404, detail="Feed not found")
    return feed


@router.post("/iocs", response_model=IOCOut, status_code=201)
async def create_ioc(body: IOCCreate, db: AsyncSession = Depends(get_db)):
    return await threat_feed_service.create_ioc(db, body.model_dump())


@router.get("/iocs/list", response_model=list[IOCOut])
async def list_iocs(
    ioc_type: str | None = None,
    active: bool | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await threat_feed_service.list_iocs(db, ioc_type=ioc_type, active=active, limit=limit, offset=offset)
