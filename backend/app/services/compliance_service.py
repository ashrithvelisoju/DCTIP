from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.compliance import ComplianceEvent, CompliancePolicy


async def create_policy(db: AsyncSession, data: dict) -> CompliancePolicy:
    cp = CompliancePolicy(**data)
    db.add(cp)
    await db.commit()
    await db.refresh(cp)
    return cp


async def list_policies(db: AsyncSession, framework: str | None = None) -> list[CompliancePolicy]:
    stmt = select(CompliancePolicy).order_by(CompliancePolicy.created_at.desc())
    if framework:
        stmt = stmt.where(CompliancePolicy.framework == framework)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_policy(db: AsyncSession, policy_id: str) -> CompliancePolicy | None:
    return await db.get(CompliancePolicy, policy_id)


async def update_policy(db: AsyncSession, policy_id: str, data: dict) -> CompliancePolicy | None:
    cp = await db.get(CompliancePolicy, policy_id)
    if cp is None:
        return None
    for key, val in data.items():
        if hasattr(cp, key) and key not in ("id", "created_at", "framework", "requirement"):
            setattr(cp, key, val)
    cp.last_checked = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(cp)
    return cp


async def create_event(db: AsyncSession, data: dict) -> ComplianceEvent:
    ev = ComplianceEvent(**data)
    db.add(ev)
    await db.commit()
    await db.refresh(ev)
    return ev


async def list_events(db: AsyncSession, policy_id: str | None = None, limit: int = 50) -> list[ComplianceEvent]:
    stmt = select(ComplianceEvent).order_by(ComplianceEvent.recorded_at.desc())
    if policy_id:
        stmt = stmt.where(ComplianceEvent.policy_id == policy_id)
    stmt = stmt.limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_summary(db: AsyncSession) -> list[dict]:
    result = await db.execute(select(CompliancePolicy))
    policies = list(result.scalars().all())

    frameworks: dict[str, dict] = {}
    for p in policies:
        fw = p.framework
        if fw not in frameworks:
            frameworks[fw] = {"framework": fw, "total_policies": 0, "met": 0, "partial": 0, "not_met": 0}
        frameworks[fw]["total_policies"] += 1
        if p.status == "met":
            frameworks[fw]["met"] += 1
        elif p.status == "partial":
            frameworks[fw]["partial"] += 1
        else:
            frameworks[fw]["not_met"] += 1

    summaries = []
    for fw_data in frameworks.values():
        total = fw_data["total_policies"]
        pct = round((fw_data["met"] + fw_data["partial"] * 0.5) / total * 100, 1) if total > 0 else 0
        fw_data["compliance_percentage"] = pct
        summaries.append(fw_data)

    return summaries
