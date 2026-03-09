from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ToolSpec(BaseModel):
    name: str
    category: str
    description: str
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    safety_level: str
    enabled: bool = True
    tags: list[str] = Field(default_factory=list)
    timeout_seconds: int = 10


class SelectedToolCallPlan(BaseModel):
    tool_name: str
    payload: dict[str, Any] = Field(default_factory=dict)
    rationale: str
    safety_level: str
    requires_confirmation: bool = False


class PolicyDecision(BaseModel):
    allowed: bool
    reason: str
    normalized_payload: dict[str, Any] = Field(default_factory=dict)
    restrictions: list[str] = Field(default_factory=list)


class ToolExecutionResult(BaseModel):
    tool_name: str
    status: str
    started_at: datetime
    finished_at: datetime
    duration_ms: int
    payload: dict[str, Any] = Field(default_factory=dict)
    error_code: str | None = None
    error_message: str | None = None
    policy_decision: str | None = None
