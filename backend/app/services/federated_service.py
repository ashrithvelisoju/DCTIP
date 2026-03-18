from __future__ import annotations

import json
import random
from datetime import datetime, timezone

import numpy as np
from sqlalchemy import func, select, update as sa_update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.federated import FLNode, FLRound, ModelVersion, PrivacySettings


async def register_node(db: AsyncSession, name: str, organization: str | None = None) -> FLNode:
    node = FLNode(name=name, organization=organization)
    db.add(node)
    await db.commit()
    await db.refresh(node)
    return node


async def list_nodes(db: AsyncSession) -> list[FLNode]:
    result = await db.execute(select(FLNode).order_by(FLNode.created_at.desc()))
    return list(result.scalars().all())


async def get_node(db: AsyncSession, node_id: str) -> FLNode | None:
    return await db.get(FLNode, node_id)


async def start_round(db: AsyncSession) -> FLRound:
    max_num = await db.execute(select(func.max(FLRound.round_number)))
    current_max = max_num.scalar() or 0

    nodes_result = await db.execute(select(FLNode).where(FLNode.status == "active"))
    active_nodes = list(nodes_result.scalars().all())
    participant_count = len(active_nodes)

    privacy = await get_privacy_settings(db)

    fl_round = FLRound(
        round_number=current_max + 1,
        status="training",
        participants=participant_count,
    )
    db.add(fl_round)
    await db.flush()

    accuracy, loss, params = _simulate_training(
        participant_count, current_max + 1, privacy
    )

    version_tag = f"v{current_max + 1}.0"
    model = ModelVersion(
        version=version_tag,
        round_id=fl_round.id,
        accuracy=accuracy,
        loss=loss,
        parameters_json=json.dumps(params),
        is_active=True,
    )

    await db.execute(
        sa_update(ModelVersion).where(ModelVersion.is_active == True).values(is_active=False)  # noqa: E712
    )

    db.add(model)

    fl_round.status = "completed"
    fl_round.accuracy = accuracy
    fl_round.loss = loss
    fl_round.model_version = version_tag
    fl_round.completed_at = datetime.now(timezone.utc)

    for node in active_nodes:
        node.last_seen = datetime.now(timezone.utc)
        node.rounds_participated += 1
        quality = random.uniform(0.6, 1.0)
        node.reputation_score = round(
            min(1.0, node.reputation_score * 0.9 + quality * 0.1), 4
        )
        node.contribution_points += int(10 * quality)

    await db.commit()
    await db.refresh(fl_round)
    return fl_round


async def list_rounds(db: AsyncSession, limit: int = 50, offset: int = 0) -> list[FLRound]:
    result = await db.execute(
        select(FLRound).order_by(FLRound.round_number.desc()).offset(offset).limit(limit)
    )
    return list(result.scalars().all())


async def get_round(db: AsyncSession, round_id: str) -> FLRound | None:
    return await db.get(FLRound, round_id)


async def list_models(db: AsyncSession) -> list[ModelVersion]:
    result = await db.execute(select(ModelVersion).order_by(ModelVersion.created_at.desc()))
    return list(result.scalars().all())


async def get_model(db: AsyncSession, model_id: str) -> ModelVersion | None:
    return await db.get(ModelVersion, model_id)


async def get_privacy_settings(db: AsyncSession) -> PrivacySettings:
    result = await db.execute(select(PrivacySettings).limit(1))
    ps = result.scalar_one_or_none()
    if ps is None:
        ps = PrivacySettings()
        db.add(ps)
        await db.commit()
        await db.refresh(ps)
    return ps


async def update_privacy_settings(db: AsyncSession, data: dict) -> PrivacySettings:
    ps = await get_privacy_settings(db)
    for key, val in data.items():
        if hasattr(ps, key) and key not in ("id", "updated_at"):
            setattr(ps, key, val)
    ps.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(ps)
    return ps


def _simulate_training(
    n_participants: int, round_num: int, privacy: PrivacySettings
) -> tuple[float, float, dict]:
    """Simulate federated averaging with differential privacy and secure aggregation."""
    np.random.seed(round_num)
    n = max(n_participants, 2)

    local_weights = [np.random.randn(10) for _ in range(n)]

    if privacy.max_grad_norm > 0:
        clipped = []
        for w in local_weights:
            norm = np.linalg.norm(w)
            if norm > privacy.max_grad_norm:
                w = w * (privacy.max_grad_norm / norm)
            clipped.append(w)
        local_weights = clipped

    if privacy.secure_aggregation:
        masks = [np.random.randn(10) for _ in range(n)]
        masked_updates = [w + m for w, m in zip(local_weights, masks)]
        aggregated = np.mean(masked_updates, axis=0) - np.mean(masks, axis=0)
    else:
        aggregated = np.mean(local_weights, axis=0)

    if privacy.epsilon > 0 and privacy.noise_multiplier > 0:
        sensitivity = privacy.max_grad_norm / n
        noise_scale = sensitivity * privacy.noise_multiplier / privacy.epsilon
        dp_noise = np.random.normal(0, noise_scale, size=10)
        aggregated = aggregated + dp_noise

    base_accuracy = 0.75 + min(round_num * 0.02, 0.20)
    dp_penalty = min(0.05, privacy.noise_multiplier * 0.02)
    accuracy = round(base_accuracy - dp_penalty + random.uniform(-0.03, 0.03), 4)
    loss = round(max(0.5 - round_num * 0.03 + dp_penalty + random.uniform(-0.02, 0.02), 0.05), 4)

    return accuracy, loss, {
        "aggregated_weights": [round(float(w), 6) for w in aggregated],
        "dp_epsilon": privacy.epsilon,
        "dp_delta": privacy.delta,
        "noise_multiplier": privacy.noise_multiplier,
        "secure_aggregation": privacy.secure_aggregation,
    }
