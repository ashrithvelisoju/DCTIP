from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid.uuid4().hex


class IntelShare(Base):
    __tablename__ = "intel_shares"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    title: Mapped[str] = mapped_column(String(256))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    threat_type: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(16), default="medium")
    ioc_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ioc_value: Mapped[str | None] = mapped_column(String(512), nullable=True)
    shared_by: Mapped[str] = mapped_column(String(128))
    organization: Mapped[str | None] = mapped_column(String(128), nullable=True)
    upvotes: Mapped[int] = mapped_column(Integer, default=0)
    ledger_tx_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class Discussion(Base):
    __tablename__ = "discussions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    intel_share_id: Mapped[str] = mapped_column(String(32), index=True)
    author: Mapped[str] = mapped_column(String(128))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
