from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


TaskStatus = Literal["pending", "in_progress", "done", "blocked", "skipped"]
ObservationType = Literal[
    "success",
    "warning",
    "recoverable_error",
    "blocking_error",
    "validation_success",
    "validation_failure",
]
SuggestedAction = Literal["continue", "retry", "replan", "finish", "halt"]
RunAction = Literal["continue", "retry", "replan", "finish", "halt"]


class StepSnapshot(BaseModel):
    step_id: str
    step_type: str
    status: str
    summary: str | None = None


class ToolCallSnapshot(BaseModel):
    tool_call_id: str
    tool_name: str
    status: str
    summary: str | None = None


class ObservationSnapshot(BaseModel):
    observation_id: str
    observation_type: str
    summary: str


class TaskSnapshot(BaseModel):
    task_id: str
    title: str
    step_type: str
    intent: str
    priority: int = 100
    status: TaskStatus = "pending"
    dependencies: list[str] = Field(default_factory=list)
    expected_artifact: str | None = None
    acceptance_hint: str | None = None


class PlanSnapshot(BaseModel):
    plan_id: str
    goal_summary: str
    assumptions: list[str] = Field(default_factory=list)
    acceptance_checks: list[str] = Field(default_factory=list)
    exit_conditions: list[str] = Field(default_factory=list)
    tasks: list[TaskSnapshot] = Field(default_factory=list)
    version: int = 1


class RuntimeContext(BaseModel):
    session_id: str
    run_id: str
    goal: str
    workspace_root: str
    current_plan: PlanSnapshot | None = None
    recent_steps: list[StepSnapshot] = Field(default_factory=list)
    recent_tool_calls: list[ToolCallSnapshot] = Field(default_factory=list)
    recent_observations: list[ObservationSnapshot] = Field(default_factory=list)
    known_files: list[str] = Field(default_factory=list)
    constraints: dict[str, Any] = Field(default_factory=dict)
    policy_profile: str = "default"


class GoalAnalysis(BaseModel):
    goal_type: str
    strategy_name: str
    expected_artifacts: list[str] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)


class SelectedStep(BaseModel):
    intent: str
    step_type: str
    rationale: str
    target_path: str | None = None
    search_query: str | None = None
    expected_outcome: str | None = None
    acceptance_hint: str | None = None


class ObservationDecision(BaseModel):
    observation_type: ObservationType
    summary: str
    facts: dict[str, Any] = Field(default_factory=dict)
    suggested_action: SuggestedAction


class RunDecision(BaseModel):
    action: RunAction
    reason: str
    run_status: str


class RunExecutionSummary(BaseModel):
    run_id: str
    session_id: str
    status: str
    summary: str | None = None
    steps_executed: int = 0
    tool_calls_executed: int = 0
