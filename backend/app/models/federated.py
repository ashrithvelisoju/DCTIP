from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid.uuid4().hex


class FLNode(Base):
    __tablename__ = "fl_nodes"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    organization: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active")
    reputation_score: Mapped[float] = mapped_column(Float, default=0.5)
    contribution_points: Mapped[int] = mapped_column(Integer, default=0)
    rounds_participated: Mapped[int] = mapped_column(Integer, default=0)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class PrivacySettings(Base):
    __tablename__ = "privacy_settings"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    epsilon: Mapped[float] = mapped_column(Float, default=1.0)
    delta: Mapped[float] = mapped_column(Float, default=1e-5)
    noise_multiplier: Mapped[float] = mapped_column(Float, default=1.0)
    max_grad_norm: Mapped[float] = mapped_column(Float, default=1.0)
    secure_aggregation: Mapped[bool] = mapped_column(Boolean, default=True)
    min_participants: Mapped[int] = mapped_column(Integer, default=2)
    share_model_updates: Mapped[bool] = mapped_column(Boolean, default=True)
    share_performance_metrics: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class FLRound(Base):
    __tablename__ = "fl_rounds"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    round_number: Mapped[int] = mapped_column(Integer, index=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    participants: Mapped[int] = mapped_column(Integer, default=0)
    accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    loss: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ledger_tx_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    version: Mapped[str] = mapped_column(String(64), unique=True)
    round_id: Mapped[str] = mapped_column(String(32), index=True)
    accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    loss: Mapped[float | None] = mapped_column(Float, nullable=True)
    parameters_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
