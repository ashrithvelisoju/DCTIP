from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.collaboration import Discussion, IntelShare
from app.services import ledger_service


async def create_intel_share(db: AsyncSession, data: dict) -> IntelShare:
    share = IntelShare(**data)
    db.add(share)
    await db.flush()

    ledger_event = await ledger_service.append_event(
        db,
        event_type="intel_shared",
        payload={
            "share_id": share.id,
            "title": share.title,
            "threat_type": share.threat_type,
            "shared_by": share.shared_by,
        },
    )
    share.ledger_tx_id = ledger_event.block_hash
    await db.commit()
    await db.refresh(share)
    return share


async def list_intel_shares(
    db: AsyncSession, threat_type: str | None = None, limit: int = 50, offset: int = 0
) -> list[IntelShare]:
    stmt = select(IntelShare).order_by(IntelShare.created_at.desc())
    if threat_type:
        stmt = stmt.where(IntelShare.threat_type == threat_type)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_intel_share(db: AsyncSession, share_id: str) -> IntelShare | None:
    return await db.get(IntelShare, share_id)


async def upvote_share(db: AsyncSession, share_id: str) -> IntelShare | None:
    share = await db.get(IntelShare, share_id)
    if share is None:
        return None
    share.upvotes += 1
    await db.commit()
    await db.refresh(share)
    return share


async def add_discussion(db: AsyncSession, share_id: str, author: str, content: str) -> Discussion:
    disc = Discussion(intel_share_id=share_id, author=author, content=content)
    db.add(disc)
    await db.commit()
    await db.refresh(disc)
    return disc


async def list_discussions(db: AsyncSession, share_id: str) -> list[Discussion]:
    result = await db.execute(
        select(Discussion).where(Discussion.intel_share_id == share_id).order_by(Discussion.created_at.asc())
    )
    return list(result.scalars().all())
