from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import NotificationChannel, NotificationLog


async def create_channel(db: AsyncSession, data: dict) -> NotificationChannel:
    ch = NotificationChannel(**data)
    db.add(ch)
    await db.commit()
    await db.refresh(ch)
    return ch


async def list_channels(db: AsyncSession) -> list[NotificationChannel]:
    result = await db.execute(select(NotificationChannel).order_by(NotificationChannel.created_at.desc()))
    return list(result.scalars().all())


async def get_channel(db: AsyncSession, channel_id: str) -> NotificationChannel | None:
    return await db.get(NotificationChannel, channel_id)


async def update_channel(db: AsyncSession, channel_id: str, data: dict) -> NotificationChannel | None:
    ch = await db.get(NotificationChannel, channel_id)
    if ch is None:
        return None
    for key, val in data.items():
        if hasattr(ch, key) and key not in ("id", "created_at", "last_sent"):
            setattr(ch, key, val)
    await db.commit()
    await db.refresh(ch)
    return ch


async def delete_channel(db: AsyncSession, channel_id: str) -> bool:
    ch = await db.get(NotificationChannel, channel_id)
    if ch is None:
        return False
    await db.delete(ch)
    await db.commit()
    return True


async def send_notification(db: AsyncSession, channel_id: str, alert_id: str | None, message: str) -> NotificationLog:
    ch = await db.get(NotificationChannel, channel_id)
    if ch is None:
        raise ValueError("Channel not found")

    status = _simulate_send(ch, message)

    log = NotificationLog(
        channel_id=channel_id,
        alert_id=alert_id,
        status=status,
        message=message,
    )
    db.add(log)
    ch.last_sent = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(log)
    return log


async def dispatch_alert(db: AsyncSession, alert_severity: str, alert_id: str, message: str) -> list[NotificationLog]:
    result = await db.execute(
        select(NotificationChannel).where(NotificationChannel.enabled == True)  # noqa: E712
    )
    channels = list(result.scalars().all())
    logs = []
    for ch in channels:
        if ch.severity_filter != "all" and ch.severity_filter != alert_severity:
            continue
        log = await send_notification(db, ch.id, alert_id, message)
        logs.append(log)
    return logs


async def list_logs(db: AsyncSession, limit: int = 50) -> list[NotificationLog]:
    result = await db.execute(
        select(NotificationLog).order_by(NotificationLog.sent_at.desc()).limit(limit)
    )
    return list(result.scalars().all())


def _simulate_send(channel: NotificationChannel, message: str) -> str:
    """Simulate sending notification. In production this would call real APIs."""
    config = json.loads(channel.config_json) if channel.config_json else {}
    senders = {
        "email": lambda: f"Email sent to {config.get('to', 'admin@org.com')}",
        "slack": lambda: f"Slack message posted to {config.get('channel', '#security')}",
        "pagerduty": lambda: f"PagerDuty incident created (key={config.get('integration_key', 'xxx')[:8]}...)",
        "webhook": lambda: f"POST to {config.get('url', 'https://hook.example.com')}",
    }
    senders.get(channel.channel_type, lambda: "Unknown channel type")()
    return "sent"
