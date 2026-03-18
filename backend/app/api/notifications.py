from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.notification import ChannelCreate, ChannelOut, ChannelUpdate, NotificationLogOut
from app.services import notification_service

router = APIRouter(prefix="/notifications", dependencies=[Depends(verify_api_key)])


@router.post("/channels", response_model=ChannelOut, status_code=201)
async def create_channel(body: ChannelCreate, db: AsyncSession = Depends(get_db)):
    return await notification_service.create_channel(db, body.model_dump())


@router.get("/channels", response_model=list[ChannelOut])
async def list_channels(db: AsyncSession = Depends(get_db)):
    return await notification_service.list_channels(db)


@router.patch("/channels/{channel_id}", response_model=ChannelOut)
async def update_channel(channel_id: str, body: ChannelUpdate, db: AsyncSession = Depends(get_db)):
    ch = await notification_service.update_channel(db, channel_id, body.model_dump(exclude_unset=True))
    if ch is None:
        raise HTTPException(status_code=404, detail="Channel not found")
    return ch


@router.delete("/channels/{channel_id}", status_code=204)
async def delete_channel(channel_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await notification_service.delete_channel(db, channel_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Channel not found")


@router.post("/test/{channel_id}", response_model=NotificationLogOut)
async def test_channel(channel_id: str, db: AsyncSession = Depends(get_db)):
    try:
        return await notification_service.send_notification(db, channel_id, None, "Test notification from DCTIP")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/logs", response_model=list[NotificationLogOut])
async def list_logs(limit: int = Query(50, le=200), db: AsyncSession = Depends(get_db)):
    return await notification_service.list_logs(db, limit=limit)
