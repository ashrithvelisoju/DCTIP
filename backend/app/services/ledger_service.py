from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ledger import LedgerEvent

GENESIS_HASH = "0" * 64


async def append_event(db: AsyncSession, event_type: str, payload: dict) -> LedgerEvent:
    max_idx = await db.execute(select(func.max(LedgerEvent.index)))
    current_max = max_idx.scalar()
    new_index = 0 if current_max is None else current_max + 1

    if new_index == 0:
        previous_hash = GENESIS_HASH
    else:
        prev = await db.execute(
            select(LedgerEvent).where(LedgerEvent.index == new_index - 1)
        )
        prev_event = prev.scalar_one()
        previous_hash = prev_event.block_hash

    payload_json = json.dumps(payload, sort_keys=True, default=str)
    payload_hash = _sha256(payload_json)
    block_hash = _sha256(f"{new_index}{previous_hash}{payload_hash}{event_type}")

    event = LedgerEvent(
        index=new_index,
        event_type=event_type,
        payload_hash=payload_hash,
        previous_hash=previous_hash,
        block_hash=block_hash,
        payload_json=payload_json,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def list_events(
    db: AsyncSession, event_type: str | None = None, limit: int = 50, offset: int = 0
) -> list[LedgerEvent]:
    stmt = select(LedgerEvent).order_by(LedgerEvent.index.desc())
    if event_type:
        stmt = stmt.where(LedgerEvent.event_type == event_type)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_event(db: AsyncSession, event_id: str) -> LedgerEvent | None:
    return await db.get(LedgerEvent, event_id)


async def verify_chain(db: AsyncSession) -> dict:
    result = await db.execute(select(LedgerEvent).order_by(LedgerEvent.index.asc()))
    events = list(result.scalars().all())

    if not events:
        return {"valid": True, "checked_blocks": 0, "first_invalid_index": None, "message": "Empty chain"}

    for i, event in enumerate(events):
        expected_payload_hash = _sha256(event.payload_json or "")
        expected_block_hash = _sha256(
            f"{event.index}{event.previous_hash}{expected_payload_hash}{event.event_type}"
        )

        if event.payload_hash != expected_payload_hash or event.block_hash != expected_block_hash:
            return {
                "valid": False,
                "checked_blocks": i + 1,
                "first_invalid_index": event.index,
                "message": f"Hash mismatch at block {event.index}",
            }

        if i > 0 and event.previous_hash != events[i - 1].block_hash:
            return {
                "valid": False,
                "checked_blocks": i + 1,
                "first_invalid_index": event.index,
                "message": f"Chain break at block {event.index}",
            }

    return {
        "valid": True,
        "checked_blocks": len(events),
        "first_invalid_index": None,
        "message": f"All {len(events)} blocks verified",
    }


async def verify_event(db: AsyncSession, event_id: str) -> dict:
    event = await db.get(LedgerEvent, event_id)
    if event is None:
        return {"valid": False, "checked_blocks": 0, "first_invalid_index": None, "message": "Event not found"}

    expected_payload_hash = _sha256(event.payload_json or "")
    expected_block_hash = _sha256(
        f"{event.index}{event.previous_hash}{expected_payload_hash}{event.event_type}"
    )

    if event.payload_hash != expected_payload_hash or event.block_hash != expected_block_hash:
        return {
            "valid": False,
            "checked_blocks": 1,
            "first_invalid_index": event.index,
            "message": f"Hash mismatch at block {event.index}",
        }

    return {"valid": True, "checked_blocks": 1, "first_invalid_index": None, "message": "Block integrity verified"}


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()
