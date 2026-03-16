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


class ToolMetricsBreakdownItem(BaseModel):
    calls_total: int = 0
    completed_total: int = 0
    failed_total: int = 0
    blocked_total: int = 0
    timed_out_total: int = 0
    avg_duration_ms: int = 0
    max_duration_ms: int = 0
    min_duration_ms: int = 0


class MetricsRunResponse(BaseModel):
    run_id: str
    duration_ms: int | None = None
    steps_total: int = 0
    tool_calls_total: int = 0

    tools_completed: int = 0
    tools_failed: int = 0
    tools_blocked: int = 0
    tools_timed_out: int = 0

    tool_avg_duration_ms: int = 0
    tool_max_duration_ms: int = 0
    tool_min_duration_ms: int = 0

    tools_breakdown: dict[str, ToolMetricsBreakdownItem] = Field(default_factory=dict)

    replans_total: int = 0
    errors_total: int = 0
    final_status: str


class MetricsRunApiResponse(MetricsRunResponse):
    run_status: str | None = None


class MetricsSystemResponse(BaseModel):
    runs_total: int = 0
    runs_completed: int = 0
    runs_failed: int = 0
    average_duration_ms: int | None = None

    tool_calls_total: int = 0
    tools_completed: int = 0
    tools_failed: int = 0
    tools_blocked: int = 0
    tools_timed_out: int = 0

    tool_avg_duration_ms: int = 0
    tool_max_duration_ms: int = 0
    tool_min_duration_ms: int = 0

    tools_breakdown: dict[str, ToolMetricsBreakdownItem] = Field(default_factory=dict)

    errors_total: int = 0
    replans_total: int = 0
