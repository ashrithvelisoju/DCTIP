from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.compliance import (
    ComplianceEventCreate, ComplianceEventOut, CompliancePolicyCreate,
    CompliancePolicyOut, CompliancePolicyUpdate, ComplianceSummaryOut,
)
from app.services import compliance_service

router = APIRouter(prefix="/compliance", dependencies=[Depends(verify_api_key)])


@router.post("/policies", response_model=CompliancePolicyOut, status_code=201)
async def create_policy(body: CompliancePolicyCreate, db: AsyncSession = Depends(get_db)):
    return await compliance_service.create_policy(db, body.model_dump())


@router.get("/policies", response_model=list[CompliancePolicyOut])
async def list_policies(framework: str | None = None, db: AsyncSession = Depends(get_db)):
    return await compliance_service.list_policies(db, framework=framework)


@router.get("/policies/{policy_id}", response_model=CompliancePolicyOut)
async def get_policy(policy_id: str, db: AsyncSession = Depends(get_db)):
    cp = await compliance_service.get_policy(db, policy_id)
    if cp is None:
        raise HTTPException(status_code=404, detail="Compliance policy not found")
    return cp


@router.patch("/policies/{policy_id}", response_model=CompliancePolicyOut)
async def update_policy(policy_id: str, body: CompliancePolicyUpdate, db: AsyncSession = Depends(get_db)):
    cp = await compliance_service.update_policy(db, policy_id, body.model_dump(exclude_unset=True))
    if cp is None:
        raise HTTPException(status_code=404, detail="Compliance policy not found")
    return cp


@router.post("/events", response_model=ComplianceEventOut, status_code=201)
async def create_event(body: ComplianceEventCreate, db: AsyncSession = Depends(get_db)):
    return await compliance_service.create_event(db, body.model_dump())


@router.get("/events", response_model=list[ComplianceEventOut])
async def list_events(policy_id: str | None = None, limit: int = Query(50, le=200), db: AsyncSession = Depends(get_db)):
    return await compliance_service.list_events(db, policy_id=policy_id, limit=limit)


@router.get("/summary", response_model=list[ComplianceSummaryOut])
async def get_summary(db: AsyncSession = Depends(get_db)):
    return await compliance_service.get_summary(db)
