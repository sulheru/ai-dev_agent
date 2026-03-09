from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class SessionResponse(BaseModel):
    session_id: str
    status: str
    created_at: datetime


class RunSummaryResponse(BaseModel):
    run_id: str
    session_id: str
    goal: str
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    duration_ms: int | None = None
    steps_total: int = 0
    tool_calls_total: int = 0
    validation_status: str | None = None
    summary: str | None = None
    workspace_root: str | None = None


class EventResponse(BaseModel):
    id: str
    event_type: str
    run_id: str | None = None
    step_id: str | None = None
    created_at: datetime
    payload: dict[str, Any] = Field(default_factory=dict)
    source: str


class MetricsRunResponse(BaseModel):
    run_id: str
    duration_ms: int | None = None
    steps_total: int = 0
    tool_calls_total: int = 0
    replans_total: int = 0
    errors_total: int = 0
    final_status: str
