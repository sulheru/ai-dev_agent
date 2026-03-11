from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from ai_developer.domain.enums import (
    MessageRole,
    MessageType,
    ObservationType,
    RunStatus,
    SessionStatus,
    StepStatus,
    StepType,
    ToolCallStatus,
    ToolExecutionStatus,
    ToolSafetyLevel,
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Session(BaseModel):
    id: str
    status: SessionStatus = SessionStatus.CREATED
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    title: str | None = None
    current_run_id: str | None = None
    active_policy_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ConversationMessage(BaseModel):
    id: str
    session_id: str
    run_id: str | None = None
    step_id: str | None = None
    role: MessageRole
    message_type: MessageType
    content: str
    reply_to_message_id: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Run(BaseModel):
    id: str
    session_id: str
    goal: str
    status: RunStatus = RunStatus.PENDING
    workspace_root: str
    summary: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    updated_at: datetime = Field(default_factory=utc_now)
    current_step_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Plan(BaseModel):
    id: str
    run_id: str
    version: int = 1
    plan_text: str
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    status: str = "active"
    metadata: dict[str, Any] = Field(default_factory=dict)


class Step(BaseModel):
    id: str
    run_id: str
    plan_id: str | None = None
    step_index: int
    title: str
    step_type: StepType = StepType.TOOL_EXECUTION
    status: StepStatus = StepStatus.PENDING
    tool_name: str | None = None
    input_payload: dict[str, Any] = Field(default_factory=dict)
    output_payload: dict[str, Any] = Field(default_factory=dict)
    error_info: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    updated_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ToolDefinition(BaseModel):
    tool_name: str
    category: str
    description: str
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    enabled: bool = True
    safety_level: ToolSafetyLevel = ToolSafetyLevel.LOW
    metadata: dict[str, Any] = Field(default_factory=dict)


class ToolCall(BaseModel):
    id: str
    run_id: str
    step_id: str
    tool_name: str
    status: ToolCallStatus = ToolCallStatus.PENDING
    input_payload: dict[str, Any] = Field(default_factory=dict)
    output_payload: dict[str, Any] = Field(default_factory=dict)
    error_info: str | None = None
    started_at: datetime = Field(default_factory=utc_now)
    finished_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Observation(BaseModel):
    id: str
    run_id: str
    step_id: str | None = None
    source_type: str = "tool_result"
    observation_type: ObservationType
    content: str
    severity: str = "info"
    created_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Event(BaseModel):
    id: str
    event_type: str
    session_id: str | None = None
    run_id: str | None = None
    step_id: str | None = None
    timestamp: datetime = Field(default_factory=utc_now)
    payload: dict[str, Any] = Field(default_factory=dict)
    source: str = "system"


class ToolExecutionRequest(BaseModel):
    run_id: str
    step_id: str
    tool_name: str
    input_payload: dict[str, Any] = Field(default_factory=dict)
    workspace_root: str
    policy: dict[str, Any] = Field(default_factory=dict)


class ToolExecutionResult(BaseModel):
    status: ToolExecutionStatus
    tool_name: str
    started_at: datetime
    finished_at: datetime
    duration_ms: int
    output_payload: dict[str, Any] = Field(default_factory=dict)
    error_info: str | None = None
