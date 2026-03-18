from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.response import (
    Playbook, PlaybookExecution, ResponseAction, ResponsePolicy, ResponseTier,
)
from app.models.threat import Incident
from app.services import ledger_service

_DEFAULT_TIERS = [
    {"tier_level": 1, "name": "Alert & Log", "min_confidence": 0.80, "max_confidence": 0.90,
     "actions_json": '["alert","log"]', "requires_approval": False, "auto_execute": True, "response_delay_seconds": 30},
    {"tier_level": 2, "name": "Alert & Isolate", "min_confidence": 0.90, "max_confidence": 0.95,
     "actions_json": '["alert","isolate_process","block_ip"]', "requires_approval": True, "auto_execute": False, "response_delay_seconds": 0},
    {"tier_level": 3, "name": "Auto-Block & Response", "min_confidence": 0.95, "max_confidence": 1.0,
     "actions_json": '["alert","block_ip","quarantine","escalate","activate_playbook"]', "requires_approval": False, "auto_execute": True, "response_delay_seconds": 0},
]


async def create_policy(db: AsyncSession, data: dict) -> ResponsePolicy:
    policy = ResponsePolicy(**data)
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    return policy


async def list_policies(db: AsyncSession) -> list[ResponsePolicy]:
    result = await db.execute(select(ResponsePolicy).order_by(ResponsePolicy.created_at.desc()))
    return list(result.scalars().all())


async def update_policy(db: AsyncSession, policy_id: str, data: dict) -> ResponsePolicy | None:
    policy = await db.get(ResponsePolicy, policy_id)
    if policy is None:
        return None
    for key, val in data.items():
        if hasattr(policy, key) and key not in ("id", "created_at"):
            setattr(policy, key, val)
    await db.commit()
    await db.refresh(policy)
    return policy


async def delete_policy(db: AsyncSession, policy_id: str) -> bool:
    policy = await db.get(ResponsePolicy, policy_id)
    if policy is None:
        return False
    await db.delete(policy)
    await db.commit()
    return True


async def list_actions(db: AsyncSession, limit: int = 50, offset: int = 0) -> list[ResponseAction]:
    result = await db.execute(
        select(ResponseAction).order_by(ResponseAction.executed_at.desc()).offset(offset).limit(limit)
    )
    return list(result.scalars().all())


async def get_action(db: AsyncSession, action_id: str) -> ResponseAction | None:
    return await db.get(ResponseAction, action_id)


# --- Tier management ---

async def get_tiers(db: AsyncSession) -> list[ResponseTier]:
    result = await db.execute(select(ResponseTier).order_by(ResponseTier.tier_level.asc()))
    tiers = list(result.scalars().all())
    if not tiers:
        for t in _DEFAULT_TIERS:
            db.add(ResponseTier(**t))
        await db.commit()
        result = await db.execute(select(ResponseTier).order_by(ResponseTier.tier_level.asc()))
        tiers = list(result.scalars().all())
    return tiers


async def update_tier(db: AsyncSession, tier_level: int, data: dict) -> ResponseTier | None:
    result = await db.execute(select(ResponseTier).where(ResponseTier.tier_level == tier_level))
    tier = result.scalar_one_or_none()
    if tier is None:
        return None
    for key, val in data.items():
        if hasattr(tier, key) and key not in ("id", "tier_level", "created_at"):
            setattr(tier, key, val)
    await db.commit()
    await db.refresh(tier)
    return tier


def _determine_tier(risk_score: float, tiers: list[ResponseTier]) -> ResponseTier | None:
    for t in sorted(tiers, key=lambda x: x.tier_level, reverse=True):
        if t.min_confidence <= risk_score <= t.max_confidence:
            return t
    return None


async def evaluate_and_respond(db: AsyncSession, incident: Incident) -> list[ResponseAction]:
    tiers = await get_tiers(db)
    tier = _determine_tier(incident.risk_score, tiers)

    result = await db.execute(
        select(ResponsePolicy).where(ResponsePolicy.enabled == True)  # noqa: E712
    )
    policies = list(result.scalars().all())
    executed: list[ResponseAction] = []

    for policy in policies:
        if not _policy_matches(policy, incident):
            continue

        action_result = _execute_action(policy, incident)

        ledger_event = await ledger_service.append_event(
            db,
            event_type="response_action",
            payload={
                "incident_id": incident.id,
                "policy_id": policy.id,
                "action": policy.action,
                "target": incident.threat_event_id,
                "dry_run": policy.dry_run,
                "tier": tier.tier_level if tier else None,
                "confidence": incident.risk_score,
            },
        )

        action = ResponseAction(
            incident_id=incident.id,
            policy_id=policy.id,
            action_type=policy.action,
            target=incident.threat_event_id,
            status="dry_run" if policy.dry_run else ("pending_approval" if tier and tier.requires_approval else "executed"),
            dry_run=policy.dry_run,
            tier_level=tier.tier_level if tier else None,
            confidence=incident.risk_score,
            details_json=json.dumps(action_result),
            ledger_tx_id=ledger_event.block_hash,
        )
        db.add(action)
        executed.append(action)

    if executed:
        incident.response_action = executed[0].action_type
        incident.ledger_tx_id = executed[0].ledger_tx_id
        incident.status = "responded"
        incident.updated_at = datetime.now(timezone.utc)
        await db.commit()

    return executed


# --- Playbook management ---

async def create_playbook(db: AsyncSession, data: dict) -> Playbook:
    pb = Playbook(**data)
    db.add(pb)
    await db.commit()
    await db.refresh(pb)
    return pb


async def list_playbooks(db: AsyncSession) -> list[Playbook]:
    result = await db.execute(select(Playbook).order_by(Playbook.created_at.desc()))
    return list(result.scalars().all())


async def update_playbook(db: AsyncSession, playbook_id: str, data: dict) -> Playbook | None:
    pb = await db.get(Playbook, playbook_id)
    if pb is None:
        return None
    for key, val in data.items():
        if hasattr(pb, key) and key not in ("id", "created_at", "times_triggered", "last_triggered"):
            setattr(pb, key, val)
    await db.commit()
    await db.refresh(pb)
    return pb


async def delete_playbook(db: AsyncSession, playbook_id: str) -> bool:
    pb = await db.get(Playbook, playbook_id)
    if pb is None:
        return False
    await db.delete(pb)
    await db.commit()
    return True


async def execute_playbook(db: AsyncSession, playbook_id: str, incident_id: str | None = None) -> PlaybookExecution:
    pb = await db.get(Playbook, playbook_id)
    if pb is None:
        raise ValueError("Playbook not found")

    steps = json.loads(pb.steps_json) if pb.steps_json else []
    results = []
    for i, step in enumerate(steps):
        results.append({"step": i + 1, "action": step.get("action", "unknown"), "status": "completed",
                        "description": step.get("description", "")})

    ledger_event = await ledger_service.append_event(
        db, event_type="playbook_executed",
        payload={"playbook_id": playbook_id, "playbook_name": pb.name,
                 "incident_id": incident_id, "steps": len(steps)},
    )

    execution = PlaybookExecution(
        playbook_id=playbook_id,
        incident_id=incident_id,
        steps_completed=len(steps),
        total_steps=len(steps),
        status="completed",
        results_json=json.dumps(results),
        ledger_tx_id=ledger_event.block_hash,
        completed_at=datetime.now(timezone.utc),
    )
    db.add(execution)

    pb.times_triggered += 1
    pb.last_triggered = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(execution)
    return execution


async def list_executions(db: AsyncSession, limit: int = 50) -> list[PlaybookExecution]:
    result = await db.execute(
        select(PlaybookExecution).order_by(PlaybookExecution.started_at.desc()).limit(limit)
    )
    return list(result.scalars().all())


def _policy_matches(policy: ResponsePolicy, incident: Incident) -> bool:
    type_match = policy.event_type_match == "*" or policy.event_type_match.lower() in incident.title.lower()
    score_match = incident.risk_score >= policy.min_risk_score
    return type_match and score_match


def _execute_action(policy: ResponsePolicy, incident: Incident) -> dict:
    actions_map = {
        "block_ip": {"action": "block_ip", "message": f"Blocked traffic from source in incident {incident.id}"},
        "quarantine": {"action": "quarantine", "message": f"Quarantined endpoint for incident {incident.id}"},
        "escalate": {"action": "escalate", "message": f"Escalated incident {incident.id} to SOC team"},
        "notify": {"action": "notify", "message": f"Notification sent for incident {incident.id}"},
        "rate_limit": {"action": "rate_limit", "message": f"Applied rate limiting for incident {incident.id}"},
        "isolate_process": {"action": "isolate_process", "message": f"Isolated suspicious process for incident {incident.id}"},
    }
    return actions_map.get(policy.action, {"action": policy.action, "message": "Custom action executed"})
