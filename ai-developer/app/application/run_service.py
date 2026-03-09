from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from app.runtime import (
    ContextBuilder,
    EventEmitter,
    GoalInterpreter,
    ObservationInterpreter,
    Planner,
    RunEvaluator,
    RunOrchestrator,
    StepSelector,
)
from app.schemas.api_requests import CreateRunRequest
from app.schemas.api_responses import RunSummaryResponse, SessionResponse
from app.state.memory_store import store
from app.tools import PolicyGate, ToolExecutor, ToolRegistry, ToolSelector


class RunService:
    def __init__(self) -> None:
        self.orchestrator = RunOrchestrator(
            context_builder=ContextBuilder(),
            goal_interpreter=GoalInterpreter(),
            planner=Planner(),
            step_selector=StepSelector(),
            tool_selector=ToolSelector(),
            policy_gate=PolicyGate(),
            tool_executor=ToolExecutor(ToolRegistry()),
            observation_interpreter=ObservationInterpreter(),
            run_evaluator=RunEvaluator(),
            event_emitter=EventEmitter(),
        )

    def create_session(self, initial_message: str | None = None) -> SessionResponse:
        session_id = f"sess_{uuid4().hex[:16]}"
        record = store.create_session(session_id=session_id, initial_message=initial_message)

        return SessionResponse(
            session_id=record["session_id"],
            status=record["status"],
            created_at=record["created_at"],
        )

    def create_run(self, request: CreateRunRequest) -> RunSummaryResponse:
        session_id = request.session_id
        if not session_id:
            session = self.create_session()
            session_id = session.session_id
        elif store.get_session(session_id) is None:
            store.create_session(session_id=session_id)

        workspace_root = request.workspace_root or "runs/default_workspace"
        run_started_at = datetime.now(UTC)

        summary = self.orchestrator.run(
            session_id=session_id,
            goal=request.goal,
            workspace_root=workspace_root,
        )

        run_finished_at = datetime.now(UTC)
        duration_ms = int((run_finished_at - run_started_at).total_seconds() * 1000)

        events = [event.model_dump() for event in self.orchestrator.get_last_run_events(summary.run_id)]
        store.save_events(summary.run_id, events)

        validation_status = None
        if any(event["event_type"] == "validation_success" for event in events):
            validation_status = "success"
        elif any(event["event_type"] == "validation_failure" for event in events):
            validation_status = "failure"

        run_record = {
            "run_id": summary.run_id,
            "session_id": summary.session_id,
            "goal": request.goal,
            "status": summary.status,
            "started_at": run_started_at,
            "finished_at": run_finished_at,
            "duration_ms": duration_ms,
            "steps_total": summary.steps_executed,
            "tool_calls_total": summary.tool_calls_executed,
            "validation_status": validation_status,
            "summary": summary.summary,
            "workspace_root": workspace_root,
        }
        store.save_run(run_record)

        return RunSummaryResponse(**run_record)
