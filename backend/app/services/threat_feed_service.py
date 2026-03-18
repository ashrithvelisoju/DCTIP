from __future__ import annotations

import random
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.threat_feed import IOC, ThreatFeed


async def create_feed(db: AsyncSession, data: dict) -> ThreatFeed:
    feed = ThreatFeed(**data)
    db.add(feed)
    await db.commit()
    await db.refresh(feed)
    return feed


async def list_feeds(db: AsyncSession) -> list[ThreatFeed]:
    result = await db.execute(select(ThreatFeed).order_by(ThreatFeed.created_at.desc()))
    return list(result.scalars().all())


async def get_feed(db: AsyncSession, feed_id: str) -> ThreatFeed | None:
    return await db.get(ThreatFeed, feed_id)


async def sync_feed(db: AsyncSession, feed_id: str) -> ThreatFeed | None:
    """Simulate syncing a feed by generating sample IOCs."""
    feed = await db.get(ThreatFeed, feed_id)
    if feed is None:
        return None

    sample_iocs = _generate_sample_iocs(feed)
    for ioc_data in sample_iocs:
        ioc = IOC(**ioc_data, feed_id=feed.id, source=feed.name)
        db.add(ioc)

    feed.last_synced = datetime.now(timezone.utc)
    feed.ioc_count += len(sample_iocs)
    await db.commit()
    await db.refresh(feed)
    return feed


async def create_ioc(db: AsyncSession, data: dict) -> IOC:
    ioc = IOC(**data)
    db.add(ioc)
    await db.commit()
    await db.refresh(ioc)
    return ioc


async def list_iocs(
    db: AsyncSession,
    ioc_type: str | None = None,
    active: bool | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[IOC]:
    stmt = select(IOC).order_by(IOC.created_at.desc())
    if ioc_type:
        stmt = stmt.where(IOC.ioc_type == ioc_type)
    if active is not None:
        stmt = stmt.where(IOC.active == active)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_ioc(db: AsyncSession, ioc_id: str) -> IOC | None:
    return await db.get(IOC, ioc_id)


def _generate_sample_iocs(feed: ThreatFeed) -> list[dict]:
    types = ["ip", "domain", "hash_md5", "hash_sha256", "url", "email"]
    severities = ["critical", "high", "medium", "low"]
    count = random.randint(3, 8)
    iocs = []
    for _ in range(count):
        t = random.choice(types)
        if t == "ip":
            val = f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
        elif t == "domain":
            val = f"malicious-{random.randint(1000,9999)}.example.com"
        elif t == "hash_md5":
            val = f"{random.getrandbits(128):032x}"
        elif t == "hash_sha256":
            val = f"{random.getrandbits(256):064x}"
        elif t == "url":
            val = f"http://evil-{random.randint(100,999)}.example.com/payload"
        else:
            val = f"attacker{random.randint(1,99)}@malicious.example.com"
        iocs.append({
            "ioc_type": t,
            "value": val,
            "threat_type": random.choice(["malware", "phishing", "c2", "ransomware"]),
            "severity": random.choice(severities),
        })
    return iocs
