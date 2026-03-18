from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.edge import EdgeDetectionCreate, EdgeDetectionOut, EdgeHeartbeat, EdgeNodeCreate, EdgeNodeOut
from app.services import edge_service

router = APIRouter(prefix="/edge", dependencies=[Depends(verify_api_key)])


@router.post("/nodes", response_model=EdgeNodeOut, status_code=201)
async def create_edge_node(body: EdgeNodeCreate, db: AsyncSession = Depends(get_db)):
    return await edge_service.create_edge_node(db, body)


@router.get("/nodes", response_model=list[EdgeNodeOut])
async def list_edge_nodes(db: AsyncSession = Depends(get_db)):
    return await edge_service.list_edge_nodes(db)


@router.get("/nodes/{node_id}", response_model=EdgeNodeOut)
async def get_edge_node(node_id: str, db: AsyncSession = Depends(get_db)):
    node = await edge_service.get_edge_node(db, node_id)
    if node is None:
        raise HTTPException(status_code=404, detail="Edge node not found")
    return node


@router.post("/nodes/{node_id}/heartbeat", response_model=EdgeNodeOut)
async def heartbeat(node_id: str, body: EdgeHeartbeat, db: AsyncSession = Depends(get_db)):
    node = await edge_service.heartbeat(db, node_id, body.cpu_usage, body.memory_usage)
    if node is None:
        raise HTTPException(status_code=404, detail="Edge node not found")
    return node


@router.post("/detections", response_model=EdgeDetectionOut, status_code=201)
async def create_detection(body: EdgeDetectionCreate, db: AsyncSession = Depends(get_db)):
    return await edge_service.create_detection(db, body)


@router.get("/detections", response_model=list[EdgeDetectionOut])
async def list_detections(
    edge_node_id: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await edge_service.list_detections(db, edge_node_id=edge_node_id, limit=limit, offset=offset)
