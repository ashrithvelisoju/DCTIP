from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.collaboration import DiscussionCreate, DiscussionOut, IntelShareCreate, IntelShareOut
from app.services import collaboration_service

router = APIRouter(prefix="/collaboration", dependencies=[Depends(verify_api_key)])


@router.post("/shares", response_model=IntelShareOut, status_code=201)
async def create_share(body: IntelShareCreate, db: AsyncSession = Depends(get_db)):
    return await collaboration_service.create_intel_share(db, body.model_dump())


@router.get("/shares", response_model=list[IntelShareOut])
async def list_shares(
    threat_type: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await collaboration_service.list_intel_shares(db, threat_type=threat_type, limit=limit, offset=offset)


@router.get("/shares/{share_id}", response_model=IntelShareOut)
async def get_share(share_id: str, db: AsyncSession = Depends(get_db)):
    share = await collaboration_service.get_intel_share(db, share_id)
    if share is None:
        raise HTTPException(status_code=404, detail="Intel share not found")
    return share


@router.post("/shares/{share_id}/upvote", response_model=IntelShareOut)
async def upvote_share(share_id: str, db: AsyncSession = Depends(get_db)):
    share = await collaboration_service.upvote_share(db, share_id)
    if share is None:
        raise HTTPException(status_code=404, detail="Intel share not found")
    return share


@router.post("/shares/{share_id}/discussions", response_model=DiscussionOut, status_code=201)
async def add_discussion(share_id: str, body: DiscussionCreate, db: AsyncSession = Depends(get_db)):
    return await collaboration_service.add_discussion(db, share_id, body.author, body.content)


@router.get("/shares/{share_id}/discussions", response_model=list[DiscussionOut])
async def list_discussions(share_id: str, db: AsyncSession = Depends(get_db)):
    return await collaboration_service.list_discussions(db, share_id)
