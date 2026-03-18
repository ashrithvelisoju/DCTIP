from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.ledger import LedgerEventOut, LedgerVerifyResult
from app.services import ledger_service

router = APIRouter(prefix="/ledger", dependencies=[Depends(verify_api_key)])


@router.get("/events", response_model=list[LedgerEventOut])
async def list_events(
    event_type: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await ledger_service.list_events(db, event_type=event_type, limit=limit, offset=offset)


@router.get("/events/{event_id}", response_model=LedgerEventOut)
async def get_event(event_id: str, db: AsyncSession = Depends(get_db)):
    event = await ledger_service.get_event(db, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Ledger event not found")
    return event


@router.get("/verify", response_model=LedgerVerifyResult)
async def verify_chain(db: AsyncSession = Depends(get_db)):
    return await ledger_service.verify_chain(db)


@router.get("/verify/{event_id}", response_model=LedgerVerifyResult)
async def verify_event(event_id: str, db: AsyncSession = Depends(get_db)):
    return await ledger_service.verify_event(db, event_id)
