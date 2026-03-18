from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.system import SystemHealthOut
from app.services import system_service

router = APIRouter(prefix="/system", dependencies=[Depends(verify_api_key)])


@router.get("/health", response_model=SystemHealthOut)
async def system_health(db: AsyncSession = Depends(get_db)):
    return await system_service.get_system_health(db)
