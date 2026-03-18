from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.response import (
    ActionOut, PlaybookCreate, PlaybookExecutionOut, PlaybookOut, PlaybookUpdate,
    PolicyCreate, PolicyOut, PolicyUpdate, TierOut, TierUpdate,
)
from app.services import response_service

router = APIRouter(prefix="/responses", dependencies=[Depends(verify_api_key)])


# --- Policies ---

@router.get("/policies", response_model=list[PolicyOut])
async def list_policies(db: AsyncSession = Depends(get_db)):
    return await response_service.list_policies(db)


@router.post("/policies", response_model=PolicyOut, status_code=201)
async def create_policy(body: PolicyCreate, db: AsyncSession = Depends(get_db)):
    return await response_service.create_policy(db, body.model_dump())


@router.patch("/policies/{policy_id}", response_model=PolicyOut)
async def update_policy(policy_id: str, body: PolicyUpdate, db: AsyncSession = Depends(get_db)):
    policy = await response_service.update_policy(db, policy_id, body.model_dump(exclude_unset=True))
    if policy is None:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.delete("/policies/{policy_id}", status_code=204)
async def delete_policy(policy_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await response_service.delete_policy(db, policy_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Policy not found")


# --- Actions ---

@router.get("/actions", response_model=list[ActionOut])
async def list_actions(
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await response_service.list_actions(db, limit=limit, offset=offset)


@router.get("/actions/{action_id}", response_model=ActionOut)
async def get_action(action_id: str, db: AsyncSession = Depends(get_db)):
    action = await response_service.get_action(db, action_id)
    if action is None:
        raise HTTPException(status_code=404, detail="Response action not found")
    return action


# --- Tiers ---

@router.get("/tiers", response_model=list[TierOut])
async def get_tiers(db: AsyncSession = Depends(get_db)):
    return await response_service.get_tiers(db)


@router.put("/tiers/{tier_level}", response_model=TierOut)
async def update_tier(tier_level: int, body: TierUpdate, db: AsyncSession = Depends(get_db)):
    tier = await response_service.update_tier(db, tier_level, body.model_dump(exclude_unset=True))
    if tier is None:
        raise HTTPException(status_code=404, detail="Tier not found")
    return tier


# --- Playbooks ---

@router.get("/playbooks", response_model=list[PlaybookOut])
async def list_playbooks(db: AsyncSession = Depends(get_db)):
    return await response_service.list_playbooks(db)


@router.post("/playbooks", response_model=PlaybookOut, status_code=201)
async def create_playbook(body: PlaybookCreate, db: AsyncSession = Depends(get_db)):
    return await response_service.create_playbook(db, body.model_dump())


@router.patch("/playbooks/{playbook_id}", response_model=PlaybookOut)
async def update_playbook(playbook_id: str, body: PlaybookUpdate, db: AsyncSession = Depends(get_db)):
    pb = await response_service.update_playbook(db, playbook_id, body.model_dump(exclude_unset=True))
    if pb is None:
        raise HTTPException(status_code=404, detail="Playbook not found")
    return pb


@router.delete("/playbooks/{playbook_id}", status_code=204)
async def delete_playbook(playbook_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await response_service.delete_playbook(db, playbook_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Playbook not found")


@router.post("/playbooks/{playbook_id}/execute", response_model=PlaybookExecutionOut, status_code=201)
async def execute_playbook(playbook_id: str, incident_id: str | None = None, db: AsyncSession = Depends(get_db)):
    try:
        return await response_service.execute_playbook(db, playbook_id, incident_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/playbooks/executions", response_model=list[PlaybookExecutionOut])
async def list_executions(limit: int = Query(50, le=200), db: AsyncSession = Depends(get_db)):
    return await response_service.list_executions(db, limit=limit)
