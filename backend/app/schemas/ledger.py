from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class LedgerEventOut(BaseModel):
    id: str
    index: int
    event_type: str
    payload_hash: str
    previous_hash: str
    block_hash: str
    payload_json: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class LedgerVerifyResult(BaseModel):
    valid: bool
    checked_blocks: int
    first_invalid_index: int | None = None
    message: str
