from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.federated import (
    ModelVersionOut, NodeOut, NodeRegister, PrivacySettingsOut,
    PrivacySettingsUpdate, RoundOut,
)
from app.services import federated_service, ledger_service

router = APIRouter(prefix="/fl", dependencies=[Depends(verify_api_key)])


@router.post("/nodes/register", response_model=NodeOut, status_code=201)
async def register_node(body: NodeRegister, db: AsyncSession = Depends(get_db)):
    return await federated_service.register_node(db, name=body.name, organization=body.organization)


@router.get("/nodes", response_model=list[NodeOut])
async def list_nodes(db: AsyncSession = Depends(get_db)):
    return await federated_service.list_nodes(db)


@router.post("/rounds/start", response_model=RoundOut, status_code=201)
async def start_round(db: AsyncSession = Depends(get_db)):
    fl_round = await federated_service.start_round(db)

    ledger_event = await ledger_service.append_event(
        db,
        event_type="fl_round_completed",
        payload={
            "round_id": fl_round.id,
            "round_number": fl_round.round_number,
            "model_version": fl_round.model_version,
            "accuracy": fl_round.accuracy,
            "loss": fl_round.loss,
            "participants": fl_round.participants,
        },
    )

    fl_round.ledger_tx_id = ledger_event.block_hash
    await db.commit()

    return fl_round


@router.get("/rounds", response_model=list[RoundOut])
async def list_rounds(
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await federated_service.list_rounds(db, limit=limit, offset=offset)


@router.get("/rounds/{round_id}", response_model=RoundOut)
async def get_round(round_id: str, db: AsyncSession = Depends(get_db)):
    fl_round = await federated_service.get_round(db, round_id)
    if fl_round is None:
        raise HTTPException(status_code=404, detail="Round not found")
    return fl_round


@router.get("/models", response_model=list[ModelVersionOut])
async def list_models(db: AsyncSession = Depends(get_db)):
    return await federated_service.list_models(db)


@router.get("/models/{model_id}", response_model=ModelVersionOut)
async def get_model(model_id: str, db: AsyncSession = Depends(get_db)):
    model = await federated_service.get_model(db, model_id)
    if model is None:
        raise HTTPException(status_code=404, detail="Model version not found")
    return model


@router.get("/privacy", response_model=PrivacySettingsOut)
async def get_privacy_settings(db: AsyncSession = Depends(get_db)):
    return await federated_service.get_privacy_settings(db)


@router.patch("/privacy", response_model=PrivacySettingsOut)
async def update_privacy_settings(body: PrivacySettingsUpdate, db: AsyncSession = Depends(get_db)):
    data = body.model_dump(exclude_unset=True)
    return await federated_service.update_privacy_settings(db, data)
