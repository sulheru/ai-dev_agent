from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from app.observability import event_types as evt
from app.runtime.context_builder import ContextBuilder
from app.runtime.event_emitter import EventEmitter
from app.runtime.goal_interpreter import GoalInterpreter
from app.runtime.observation_interpreter import ObservationInterpreter
from app.runtime.planner import Planner
from app.runtime.run_evaluator import RunEvaluator
from app.runtime.step_selector import StepSelector
from app.schemas import (
    ObservationSnapshot,
    RunExecutionSummary,
    RuntimeContext,
    StepSnapshot,
    ToolCallSnapshot,
)
from app.tools import PolicyGate, ToolExecutor, ToolSelector


@dataclass
class InMemoryRunState:
    session_id: str
    run_id: str
    goal: str
    workspace_root: str
    events: list = field(default_factory=list)
    steps_executed: int = 0
    tool_calls_executed: int = 0
    started_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    finished_at: datetime | None = None


class RunOrchestrator:
    def __init__(
        self,
        context_builder: ContextBuilder,
        goal_interpreter: GoalInterpreter,
        planner: Planner,
        step_selector: StepSelector,
        tool_selector: ToolSelector,
        policy_gate: PolicyGate,
        tool_executor: ToolExecutor,
        observation_interpreter: ObservationInterpreter,
        run_evaluator: RunEvaluator,
        event_emitter: EventEmitter,
        max_steps_per_run: int = 20,
        max_replans_per_run: int = 3,
    ) -> None:
        self.context_builder = context_builder
        self.goal_interpreter = goal_interpreter
        self.planner = planner
        self.step_selector = step_selector
        self.tool_selector = tool_selector
        self.policy_gate = policy_gate
        self.tool_executor = tool_executor
        self.observation_interpreter = observation_interpreter
        self.run_evaluator = run_evaluator
        self.event_emitter = event_emitter
        self.max_steps_per_run = max_steps_per_run
        self.max_replans_per_run = max_replans_per_run
        self._last_run_events: dict[str, list] = {}

    def run(
        self,
        *,
        session_id: str,
        goal: str,
        workspace_root: str,
        run_id: str | None = None,
    ) -> RunExecutionSummary:
        state = InMemoryRunState(
            session_id=session_id,
            run_id=run_id or f"run_{uuid4().hex[:16]}",
            goal=goal,
            workspace_root=workspace_root,
        )

        context = self.context_builder.build(
            session_id=state.session_id,
            run_id=state.run_id,
            goal=state.goal,
            workspace_root=state.workspace_root,
        )

        self._emit(state, evt.RUN_CREATED, {"goal": goal, "workspace_root": workspace_root})
        self._emit(state, evt.RUN_STARTED, {"goal": goal})

        analysis = self.goal_interpreter.interpret(goal, context)
        self._emit(
            state,
            evt.GOAL_INTERPRETED,
            {
                "goal_type": analysis.goal_type,
                "strategy_name": analysis.strategy_name,
                "expected_artifacts": analysis.expected_artifacts,
                "risk_flags": analysis.risk_flags,
            },
        )

        plan = self.planner.build_initial_plan(analysis, context)
        context.current_plan = plan
        self._emit(
            state,
            evt.PLAN_CREATED,
            {
                "plan_id": plan.plan_id,
                "version": plan.version,
                "tasks_total": len(plan.tasks),
            },
        )

        replans = 0

        while state.steps_executed < self.max_steps_per_run:
            context = self.context_builder.refresh(context)

            selected_step = self.step_selector.select_next_step(context)
            step_id = f"step_{uuid4().hex[:12]}"

            self._emit(
                state,
                evt.STEP_SELECTED,
                {
                    "step_id": step_id,
                    "intent": selected_step.intent,
                    "step_type": selected_step.step_type,
                    "target_path": selected_step.target_path,
                },
                step_id=step_id,
            )

            tool_plan = self.tool_selector.select_tool(selected_step, context)
            self._emit(
                state,
                evt.TOOL_SELECTED,
                {
                    "step_id": step_id,
                    "tool_name": tool_plan.tool_name,
                    "payload": tool_plan.payload,
                },
                step_id=step_id,
            )

            policy = self.policy_gate.check(tool_plan, context)
            if not policy.allowed:
                state.tool_calls_executed += 1

                self._emit(
                    state,
                    evt.POLICY_CHECK_BLOCKED,
                    {
                        "step_id": step_id,
                        "tool_name": tool_plan.tool_name,
                        "reason": policy.reason,
                        "restrictions": policy.restrictions,
                    },
                    step_id=step_id,
                )
                self._emit(
                    state,
                    evt.TOOL_CALL_BLOCKED,
                    {
                        "step_id": step_id,
                        "tool_name": tool_plan.tool_name,
                        "status": "blocked",
                        "duration_ms": None,
                        "error_code": "policy_blocked",
                        "error_message": policy.reason,
                        "payload": {
                            "restrictions": policy.restrictions,
                        },
                    },
                    step_id=step_id,
                )
                self._emit(
                    state,
                    evt.RUN_FAILED,
                    {
                        "reason": f"Policy blocked tool call: {policy.reason}",
                    },
                )
                state.finished_at = datetime.now(UTC)
                summary = RunExecutionSummary(
                    run_id=state.run_id,
                    session_id=state.session_id,
                    status="failed",
                    summary=f"Policy blocked tool call: {policy.reason}",
                    steps_executed=state.steps_executed,
                    tool_calls_executed=state.tool_calls_executed,
                )
                self._last_run_events[state.run_id] = list(state.events)
                return summary

            self._emit(
                state,
                evt.POLICY_CHECK_PASSED,
                {
                    "step_id": step_id,
                    "tool_name": tool_plan.tool_name,
                    "reason": policy.reason,
                    "normalized_payload": policy.normalized_payload,
                },
                step_id=step_id,
            )

            tool_plan = tool_plan.model_copy(update={"payload": policy.normalized_payload})

            self._mark_current_task_in_progress(context, selected_step)

            self._emit(
                state,
                evt.TOOL_CALL_STARTED,
                {
                    "step_id": step_id,
                    "tool_name": tool_plan.tool_name,
                },
                step_id=step_id,
            )

            result = self.tool_executor.execute(tool_plan, context)
            state.tool_calls_executed += 1

            tool_event_type = evt.TOOL_CALL_COMPLETED if result.status == "success" else evt.TOOL_CALL_FAILED
            if result.status == "timeout":
                tool_event_type = evt.TOOL_CALL_TIMEOUT

            self._emit(
                state,
                tool_event_type,
                {
                    "step_id": step_id,
                    "tool_name": result.tool_name,
                    "status": result.status,
                    "duration_ms": result.duration_ms,
                    "error_code": result.error_code,
                    "error_message": result.error_message,
                    "payload": result.payload,
                },
                step_id=step_id,
            )

            observation = self.observation_interpreter.interpret(result, selected_step, context)
            self._emit(
                state,
                evt.OBSERVATION_RECORDED,
                {
                    "step_id": step_id,
                    "observation_type": observation.observation_type,
                    "summary": observation.summary,
                    "facts": observation.facts,
                    "suggested_action": observation.suggested_action,
                },
                step_id=step_id,
            )

            context.recent_steps.append(
                StepSnapshot(
                    step_id=step_id,
                    step_type=selected_step.step_type,
                    status="completed" if result.status == "success" else "failed",
                    summary=selected_step.rationale,
                )
            )
            context.recent_tool_calls.append(
                ToolCallSnapshot(
                    tool_call_id=f"tool_{uuid4().hex[:12]}",
                    tool_name=result.tool_name,
                    status=result.status,
                    summary=observation.summary,
                )
            )
            context.recent_observations.append(
                ObservationSnapshot(
                    observation_id=f"obs_{uuid4().hex[:12]}",
                    observation_type=observation.observation_type,
                    summary=observation.summary,
                )
            )

            state.steps_executed += 1
            self._mark_current_task_done_or_blocked(context, selected_step, result.status)

            decision = self.run_evaluator.evaluate(context, observation)

            if decision.action == "finish":
                final_event = (
                    evt.VALIDATION_SUCCESS
                    if observation.observation_type == "validation_success"
                    else evt.RUN_COMPLETED
                )
                self._emit(
                    state,
                    final_event,
                    {
                        "reason": decision.reason,
                        "steps_executed": state.steps_executed,
                        "tool_calls_executed": state.tool_calls_executed,
                    },
                )
                if final_event != evt.RUN_COMPLETED:
                    self._emit(
                        state,
                        evt.RUN_COMPLETED,
                        {
                            "reason": decision.reason,
                            "steps_executed": state.steps_executed,
                            "tool_calls_executed": state.tool_calls_executed,
                        },
                    )

                state.finished_at = datetime.now(UTC)
                summary = RunExecutionSummary(
                    run_id=state.run_id,
                    session_id=state.session_id,
                    status="completed",
                    summary=decision.reason,
                    steps_executed=state.steps_executed,
                    tool_calls_executed=state.tool_calls_executed,
                )
                self._last_run_events[state.run_id] = list(state.events)
                return summary

            if decision.action == "halt":
                self._emit(
                    state,
                    evt.RUN_FAILED,
                    {
                        "reason": decision.reason,
                        "steps_executed": state.steps_executed,
                        "tool_calls_executed": state.tool_calls_executed,
                    },
                )
                state.finished_at = datetime.now(UTC)
                summary = RunExecutionSummary(
                    run_id=state.run_id,
                    session_id=state.session_id,
                    status="failed",
                    summary=decision.reason,
                    steps_executed=state.steps_executed,
                    tool_calls_executed=state.tool_calls_executed,
                )
                self._last_run_events[state.run_id] = list(state.events)
                return summary

            if decision.action == "replan":
                if replans >= self.max_replans_per_run:
                    self._emit(
                        state,
                        evt.RUN_FAILED,
                        {
                            "reason": "Se alcanzó el máximo de replanificaciones permitidas.",
                            "steps_executed": state.steps_executed,
                            "tool_calls_executed": state.tool_calls_executed,
                        },
                    )
                    state.finished_at = datetime.now(UTC)
                    summary = RunExecutionSummary(
                        run_id=state.run_id,
                        session_id=state.session_id,
                        status="failed",
                        summary="Se alcanzó el máximo de replanificaciones permitidas.",
                        steps_executed=state.steps_executed,
                        tool_calls_executed=state.tool_calls_executed,
                    )
                    self._last_run_events[state.run_id] = list(state.events)
                    return summary

                replans += 1
                self._emit(
                    state,
                    evt.REPLANNING_STARTED,
                    {
                        "step_id": step_id,
                        "replans_total": replans,
                    },
                    step_id=step_id,
                )
                context.current_plan = self.planner.replan(context, observation)
                self._emit(
                    state,
                    evt.REPLANNING_COMPLETED,
                    {
                        "plan_id": context.current_plan.plan_id,
                        "version": context.current_plan.version,
                        "tasks_total": len(context.current_plan.tasks),
                        "replans_total": replans,
                    },
                )
                continue

            continue

        self._emit(
            state,
            evt.RUN_FAILED,
            {
                "reason": "Se alcanzó el máximo de pasos permitidos.",
                "steps_executed": state.steps_executed,
                "tool_calls_executed": state.tool_calls_executed,
            },
        )
        state.finished_at = datetime.now(UTC)
        summary = RunExecutionSummary(
            run_id=state.run_id,
            session_id=state.session_id,
            status="failed",
            summary="Se alcanzó el máximo de pasos permitidos.",
            steps_executed=state.steps_executed,
            tool_calls_executed=state.tool_calls_executed,
        )
        self._last_run_events[state.run_id] = list(state.events)
        return summary

    def get_last_run_events(self, run_id: str) -> list:
        return list(self._last_run_events.get(run_id, []))

    def _emit(self, state: InMemoryRunState, event_type: str, payload: dict, step_id: str | None = None) -> None:
        event = self.event_emitter.emit(
            event_type=event_type,
            session_id=state.session_id,
            run_id=state.run_id,
            payload=payload,
            step_id=step_id,
        )
        state.events.append(event)

    def _mark_current_task_in_progress(self, context: RuntimeContext, selected_step) -> None:
        if context.current_plan is None:
            return

        for task in context.current_plan.tasks:
            if task.intent == selected_step.intent and task.status == "pending":
                task.status = "in_progress"
                return

    def _mark_current_task_done_or_blocked(self, context: RuntimeContext, selected_step, result_status: str) -> None:
        if context.current_plan is None:
            return

        for task in context.current_plan.tasks:
            if task.intent == selected_step.intent and task.status in {"pending", "in_progress", "blocked"}:
                task.status = "done" if result_status == "success" else "blocked"
                return
