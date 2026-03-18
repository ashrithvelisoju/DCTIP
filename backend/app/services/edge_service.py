from __future__ import annotations

import random
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.edge import EdgeDetection, EdgeNode
from app.schemas.edge import EdgeDetectionCreate, EdgeNodeCreate


async def create_edge_node(db: AsyncSession, data: EdgeNodeCreate) -> EdgeNode:
    node = EdgeNode(**data.model_dump())
    db.add(node)
    await db.commit()
    await db.refresh(node)
    return node


async def list_edge_nodes(db: AsyncSession) -> list[EdgeNode]:
    result = await db.execute(select(EdgeNode).order_by(EdgeNode.created_at.desc()))
    return list(result.scalars().all())


async def get_edge_node(db: AsyncSession, node_id: str) -> EdgeNode | None:
    return await db.get(EdgeNode, node_id)


async def heartbeat(db: AsyncSession, node_id: str, cpu: float, memory: float) -> EdgeNode | None:
    node = await db.get(EdgeNode, node_id)
    if node is None:
        return None
    node.cpu_usage = cpu
    node.memory_usage = memory
    node.status = "online"
    node.last_heartbeat = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(node)
    return node


async def create_detection(db: AsyncSession, data: EdgeDetectionCreate) -> EdgeDetection:
    risk_score = round(random.uniform(0.3, 1.0), 4)
    detection = EdgeDetection(
        edge_node_id=data.edge_node_id,
        event_type=data.event_type,
        severity=data.severity,
        risk_score=risk_score,
        source_ip=data.source_ip,
        details=data.details,
    )
    db.add(detection)

    node = await db.get(EdgeNode, data.edge_node_id)
    if node:
        node.threats_detected += 1

    if risk_score >= 0.6:
        detection.forwarded_to_central = True

    await db.commit()
    await db.refresh(detection)
    return detection


async def list_detections(
    db: AsyncSession, edge_node_id: str | None = None, limit: int = 50, offset: int = 0
) -> list[EdgeDetection]:
    stmt = select(EdgeDetection).order_by(EdgeDetection.detected_at.desc())
    if edge_node_id:
        stmt = stmt.where(EdgeDetection.edge_node_id == edge_node_id)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())
