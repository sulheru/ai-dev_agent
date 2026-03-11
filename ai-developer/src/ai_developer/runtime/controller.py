from __future__ import annotations

from pathlib import Path

from ai_developer.common.ids import new_id
from ai_developer.common.time import utc_now, utc_now_iso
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
)
from ai_developer.domain.models import (
    ConversationMessage,
    Event,
    Observation,
    Plan,
    Run,
    Session,
    Step,
    ToolCall,
    ToolExecutionRequest,
)
from ai_developer.persistence.event_store import EventStore
from ai_developer.persistence.repositories import (
    MessageRepository,
    ObservationRepository,
    PlanRepository,
    RunRepository,
    SessionRepository,
    StepRepository,
    ToolCallRepository,
)
from ai_developer.runtime.context_builder import build_context
from ai_developer.runtime.observation import observation_from_tool_result
from ai_developer.runtime.planner import create_plan
from ai_developer.tools.executor import ToolExecutor


README_CONTENT = "# AI Developer V1\n\nREADME creado automáticamente por el runtime.\n"


def _normalize_tool_execution_status(status: str | ToolExecutionStatus) -> ToolExecutionStatus:
    if isinstance(status, ToolExecutionStatus):
        return status
    try:
        return ToolExecutionStatus(status)
    except ValueError:
        return ToolExecutionStatus.FAILED


def _tool_call_status_from_result(status: str | ToolExecutionStatus) -> ToolCallStatus:
    normalized = _normalize_tool_execution_status(status)
    mapping = {
        ToolExecutionStatus.COMPLETED: ToolCallStatus.COMPLETED,
        ToolExecutionStatus.BLOCKED: ToolCallStatus.BLOCKED,
        ToolExecutionStatus.TIMED_OUT: ToolCallStatus.TIMED_OUT,
        ToolExecutionStatus.CANCELLED: ToolCallStatus.CANCELLED,
        ToolExecutionStatus.FAILED: ToolCallStatus.FAILED,
    }
    return mapping[normalized]


def _failure_observation_type_from_result(status: str | ToolExecutionStatus) -> ObservationType:
    normalized = _normalize_tool_execution_status(status)
    if normalized == ToolExecutionStatus.BLOCKED:
        return ObservationType.BLOCKING_ERROR
    if normalized == ToolExecutionStatus.TIMED_OUT:
        return ObservationType.RECOVERABLE_ERROR
    return ObservationType.RECOVERABLE_ERROR


class RuntimeController:
    def __init__(self) -> None:
        self.session_repo = SessionRepository()
        self.message_repo = MessageRepository()
        self.run_repo = RunRepository()
        self.plan_repo = PlanRepository()
        self.step_repo = StepRepository()
        self.tool_call_repo = ToolCallRepository()
        self.observation_repo = ObservationRepository()
        self.event_store = EventStore()
        self.tool_executor = ToolExecutor()

    def execute_minimal_run(self, goal: str, workspace_root: str) -> dict:
        now = utc_now()
        workspace_path = Path(workspace_root).resolve()

        if workspace_path.exists() and not workspace_path.is_dir():
            raise ValueError(f"workspace_root is not a directory: {workspace_path}")

        workspace_was_created = False
        if not workspace_path.exists():
            workspace_path.mkdir(parents=True, exist_ok=True)
            workspace_was_created = True

        session = Session(
            id=new_id("sess"),
            status=SessionStatus.ACTIVE,
            created_at=now,
            updated_at=now,
        )
        self.session_repo.create(session)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="session_created",
                session_id=session.id,
                payload={"status": session.status.value},
            )
        )

        message = ConversationMessage(
            id=new_id("msg"),
            session_id=session.id,
            role=MessageRole.USER,
            message_type=MessageType.USER_MESSAGE,
            content=goal,
        )
        self.message_repo.create(message)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="user_message_received",
                session_id=session.id,
                payload={"message_id": message.id, "content": goal},
            )
        )

        run = Run(
            id=new_id("run"),
            session_id=session.id,
            goal=goal,
            status=RunStatus.PENDING,
            workspace_root=str(workspace_path),
        )
        self.run_repo.create(run)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="run_created",
                session_id=session.id,
                run_id=run.id,
                payload={
                    "goal": run.goal,
                    "workspace_root": run.workspace_root,
                    "workspace_was_created": workspace_was_created,
                },
            )
        )

        started_at = utc_now_iso()
        self.run_repo.update_status(
            run_id=run.id,
            status=RunStatus.RUNNING.value,
            started_at=started_at,
            updated_at=started_at,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="run_started",
                session_id=session.id,
                run_id=run.id,
                payload={"started_at": started_at},
            )
        )

        context = build_context(goal=goal, workspace_root=str(workspace_path))
        context["workspace_was_created"] = workspace_was_created

        plan_text = create_plan(goal)
        plan = Plan(
            id=new_id("plan"),
            run_id=run.id,
            version=1,
            plan_text=plan_text,
        )
        self.plan_repo.create(plan)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="plan_created",
                session_id=session.id,
                run_id=run.id,
                payload={
                    "plan_id": plan.id,
                    "version": 1,
                    "plan_text": plan_text,
                    "context": context,
                },
            )
        )

        readme_exists = False
        created_readme = False
        readme_validated = False
        root_items: list[dict] = []

        # STEP 1: list_directory
        step1 = Step(
            id=new_id("step"),
            run_id=run.id,
            plan_id=plan.id,
            step_index=1,
            title="Listar directorio raíz",
            step_type=StepType.TOOL_EXECUTION,
            status=StepStatus.PENDING,
            tool_name="list_directory",
            input_payload={"path": "."},
        )
        self.step_repo.create(step1)

        step1_started = utc_now_iso()
        self.step_repo.update(
            step_id=step1.id,
            status=StepStatus.RUNNING.value,
            started_at=step1_started,
            updated_at=step1_started,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="step_started",
                session_id=session.id,
                run_id=run.id,
                step_id=step1.id,
                payload={"title": step1.title, "tool_name": step1.tool_name},
            )
        )

        tool_call1 = ToolCall(
            id=new_id("tc"),
            run_id=run.id,
            step_id=step1.id,
            tool_name="list_directory",
            status=ToolCallStatus.RUNNING,
            input_payload={"path": "."},
        )
        self.tool_call_repo.create(tool_call1)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="tool_call_started",
                session_id=session.id,
                run_id=run.id,
                step_id=step1.id,
                payload={
                    "tool_call_id": tool_call1.id,
                    "tool_name": tool_call1.tool_name,
                    "input_payload": tool_call1.input_payload,
                },
            )
        )

        result1 = self.tool_executor.execute(
            ToolExecutionRequest(
                run_id=run.id,
                step_id=step1.id,
                tool_name="list_directory",
                input_payload={"path": "."},
                workspace_root=str(workspace_path),
                policy={},
            )
        )

        tool_call1_status = _tool_call_status_from_result(result1.status).value
        self.tool_call_repo.update(
            tool_call_id=tool_call1.id,
            status=tool_call1_status,
            output_payload=result1.output_payload,
            error_text=result1.error_info,
            completed_at=result1.finished_at.isoformat(),
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="tool_call_completed",
                session_id=session.id,
                run_id=run.id,
                step_id=step1.id,
                payload={
                    "tool_call_id": tool_call1.id,
                    "tool_name": result1.tool_name,
                    "status": result1.status,
                    "output_payload": result1.output_payload,
                    "error_info": result1.error_info,
                },
            )
        )

        if result1.status == "completed":
            root_items = result1.output_payload.get("items", [])
            readme_exists = any(item.get("name") == "README.md" and item.get("is_file") for item in root_items)
            obs_type, obs_text = observation_from_tool_result(
                "list_directory",
                result1.status,
                f"directorio listado; readme_exists={readme_exists}; workspace_was_created={workspace_was_created}",
            )
            step1_status = StepStatus.COMPLETED.value
        else:
            obs_type = _failure_observation_type_from_result(result1.status)
            obs_text = f"list_directory falló: {result1.error_info}"
            step1_status = StepStatus.FAILED.value

        observation1 = Observation(
            id=new_id("obs"),
            run_id=run.id,
            step_id=step1.id,
            observation_type=obs_type,
            content=obs_text,
        )
        self.observation_repo.create(observation1)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="observation_recorded",
                session_id=session.id,
                run_id=run.id,
                step_id=step1.id,
                payload={
                    "observation_id": observation1.id,
                    "observation_type": observation1.observation_type.value,
                    "content": observation1.content,
                },
            )
        )

        step1_completed = utc_now_iso()
        self.step_repo.update(
            step_id=step1.id,
            status=step1_status,
            output_payload=result1.output_payload,
            error_text=result1.error_info,
            completed_at=step1_completed,
            updated_at=step1_completed,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="step_completed",
                session_id=session.id,
                run_id=run.id,
                step_id=step1.id,
                payload={"status": step1_status},
            )
        )

        if result1.status != "completed":
            summary = f"Run failed: no se pudo listar el workspace. Error: {result1.error_info}"
            completed_at = utc_now_iso()
            self.run_repo.update_status(
                run_id=run.id,
                status=RunStatus.FAILED.value,
                completed_at=completed_at,
                summary=summary,
                updated_at=completed_at,
            )
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="run_failed",
                    session_id=session.id,
                    run_id=run.id,
                    payload={"summary": summary},
                )
            )
            return {
                "session_id": session.id,
                "run_id": run.id,
                "status": "failed",
                "summary": summary,
            }

        # STEP 2: write_file (solo si falta README)
        if not readme_exists:
            step2 = Step(
                id=new_id("step"),
                run_id=run.id,
                plan_id=plan.id,
                step_index=2,
                title="Crear README.md",
                step_type=StepType.TOOL_EXECUTION,
                status=StepStatus.PENDING,
                tool_name="write_file",
                input_payload={
                    "path": "README.md",
                    "content": README_CONTENT,
                },
            )
            self.step_repo.create(step2)

            step2_started = utc_now_iso()
            self.step_repo.update(
                step_id=step2.id,
                status=StepStatus.RUNNING.value,
                started_at=step2_started,
                updated_at=step2_started,
            )
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="step_started",
                    session_id=session.id,
                    run_id=run.id,
                    step_id=step2.id,
                    payload={"title": step2.title, "tool_name": step2.tool_name},
                )
            )

            tool_call2 = ToolCall(
                id=new_id("tc"),
                run_id=run.id,
                step_id=step2.id,
                tool_name="write_file",
                status=ToolCallStatus.RUNNING,
                input_payload=step2.input_payload,
            )
            self.tool_call_repo.create(tool_call2)
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="tool_call_started",
                    session_id=session.id,
                    run_id=run.id,
                    step_id=step2.id,
                    payload={
                        "tool_call_id": tool_call2.id,
                        "tool_name": tool_call2.tool_name,
                        "input_payload": tool_call2.input_payload,
                    },
                )
            )

            result2 = self.tool_executor.execute(
                ToolExecutionRequest(
                    run_id=run.id,
                    step_id=step2.id,
                    tool_name="write_file",
                    input_payload=step2.input_payload,
                    workspace_root=str(workspace_path),
                    policy={},
                )
            )

            tool_call2_status = _tool_call_status_from_result(result2.status).value
            self.tool_call_repo.update(
                tool_call_id=tool_call2.id,
                status=tool_call2_status,
                output_payload=result2.output_payload,
                error_text=result2.error_info,
                completed_at=result2.finished_at.isoformat(),
            )
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="tool_call_completed",
                    session_id=session.id,
                    run_id=run.id,
                    step_id=step2.id,
                    payload={
                        "tool_call_id": tool_call2.id,
                        "tool_name": result2.tool_name,
                        "status": result2.status,
                        "output_payload": result2.output_payload,
                        "error_info": result2.error_info,
                    },
                )
            )

            if result2.status == "completed":
                created_readme = True
                obs2_type, obs2_text = observation_from_tool_result(
                    "write_file",
                    result2.status,
                    "README.md creado correctamente",
                )
                step2_status = StepStatus.COMPLETED.value
            else:
                obs2_type = _failure_observation_type_from_result(result2.status)
                obs2_text = f"write_file falló: {result2.error_info}"
                step2_status = StepStatus.FAILED.value

            observation2 = Observation(
                id=new_id("obs"),
                run_id=run.id,
                step_id=step2.id,
                observation_type=obs2_type,
                content=obs2_text,
            )
            self.observation_repo.create(observation2)
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="observation_recorded",
                    session_id=session.id,
                    run_id=run.id,
                    step_id=step2.id,
                    payload={
                        "observation_id": observation2.id,
                        "observation_type": observation2.observation_type.value,
                        "content": observation2.content,
                    },
                )
            )

            step2_completed = utc_now_iso()
            self.step_repo.update(
                step_id=step2.id,
                status=step2_status,
                output_payload=result2.output_payload,
                error_text=result2.error_info,
                completed_at=step2_completed,
                updated_at=step2_completed,
            )
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="step_completed",
                    session_id=session.id,
                    run_id=run.id,
                    step_id=step2.id,
                    payload={"status": step2_status},
                )
            )

            if result2.status != "completed":
                summary = f"Run failed: no se pudo crear README.md. Error: {result2.error_info}"
                completed_at = utc_now_iso()
                self.run_repo.update_status(
                    run_id=run.id,
                    status=RunStatus.FAILED.value,
                    completed_at=completed_at,
                    summary=summary,
                    updated_at=completed_at,
                )
                self.event_store.append(
                    Event(
                        id=new_id("evt"),
                        event_type="run_failed",
                        session_id=session.id,
                        run_id=run.id,
                        payload={"summary": summary},
                    )
                )
                return {
                    "session_id": session.id,
                    "run_id": run.id,
                    "status": "failed",
                    "summary": summary,
                }

        # STEP 3: read_file validation
        step3 = Step(
            id=new_id("step"),
            run_id=run.id,
            plan_id=plan.id,
            step_index=3,
            title="Validar README.md",
            step_type=StepType.TOOL_EXECUTION,
            status=StepStatus.PENDING,
            tool_name="read_file",
            input_payload={"path": "README.md"},
        )
        self.step_repo.create(step3)

        step3_started = utc_now_iso()
        self.step_repo.update(
            step_id=step3.id,
            status=StepStatus.RUNNING.value,
            started_at=step3_started,
            updated_at=step3_started,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="step_started",
                session_id=session.id,
                run_id=run.id,
                step_id=step3.id,
                payload={"title": step3.title, "tool_name": step3.tool_name},
            )
        )

        tool_call3 = ToolCall(
            id=new_id("tc"),
            run_id=run.id,
            step_id=step3.id,
            tool_name="read_file",
            status=ToolCallStatus.RUNNING,
            input_payload=step3.input_payload,
        )
        self.tool_call_repo.create(tool_call3)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="tool_call_started",
                session_id=session.id,
                run_id=run.id,
                step_id=step3.id,
                payload={
                    "tool_call_id": tool_call3.id,
                    "tool_name": tool_call3.tool_name,
                    "input_payload": tool_call3.input_payload,
                },
            )
        )

        result3 = self.tool_executor.execute(
            ToolExecutionRequest(
                run_id=run.id,
                step_id=step3.id,
                tool_name="read_file",
                input_payload=step3.input_payload,
                workspace_root=str(workspace_path),
                policy={},
            )
        )

        tool_call3_status = _tool_call_status_from_result(result3.status).value
        self.tool_call_repo.update(
            tool_call_id=tool_call3.id,
            status=tool_call3_status,
            output_payload=result3.output_payload,
            error_text=result3.error_info,
            completed_at=result3.finished_at.isoformat(),
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="tool_call_completed",
                session_id=session.id,
                run_id=run.id,
                step_id=step3.id,
                payload={
                    "tool_call_id": tool_call3.id,
                    "tool_name": result3.tool_name,
                    "status": result3.status,
                    "output_payload": result3.output_payload,
                    "error_info": result3.error_info,
                },
            )
        )

        if result3.status == "completed":
            content = result3.output_payload.get("content", "")
            if content == README_CONTENT:
                readme_validated = True
                obs3_type = ObservationType.VALIDATION_SUCCESS
                obs3_text = "read_file: validación correcta; README.md coincide con el contenido esperado"
                step3_status = StepStatus.COMPLETED.value
            else:
                obs3_type = ObservationType.VALIDATION_FAILURE
                obs3_text = "read_file: validación fallida; README.md no coincide con el contenido esperado"
                step3_status = StepStatus.FAILED.value
        else:
            obs3_type = _failure_observation_type_from_result(result3.status)
            obs3_text = f"read_file falló: {result3.error_info}"
            step3_status = StepStatus.FAILED.value

        observation3 = Observation(
            id=new_id("obs"),
            run_id=run.id,
            step_id=step3.id,
            observation_type=obs3_type,
            content=obs3_text,
        )
        self.observation_repo.create(observation3)
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="observation_recorded",
                session_id=session.id,
                run_id=run.id,
                step_id=step3.id,
                payload={
                    "observation_id": observation3.id,
                    "observation_type": observation3.observation_type.value,
                    "content": observation3.content,
                },
            )
        )

        step3_completed = utc_now_iso()
        self.step_repo.update(
            step_id=step3.id,
            status=step3_status,
            output_payload=result3.output_payload,
            error_text=result3.error_info if step3_status == StepStatus.FAILED.value else None,
            completed_at=step3_completed,
            updated_at=step3_completed,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="step_completed",
                session_id=session.id,
                run_id=run.id,
                step_id=step3.id,
                payload={"status": step3_status},
            )
        )

        if not readme_validated:
            summary = "Run failed: README.md existe pero la validación final no fue satisfactoria."
            completed_at = utc_now_iso()
            self.run_repo.update_status(
                run_id=run.id,
                status=RunStatus.FAILED.value,
                completed_at=completed_at,
                summary=summary,
                updated_at=completed_at,
            )
            self.event_store.append(
                Event(
                    id=new_id("evt"),
                    event_type="run_failed",
                    session_id=session.id,
                    run_id=run.id,
                    payload={"summary": summary},
                )
            )
            return {
                "session_id": session.id,
                "run_id": run.id,
                "status": "failed",
                "summary": summary,
                "readme_exists_initially": readme_exists,
                "readme_created": created_readme,
                "readme_validated": readme_validated,
                "workspace_root": str(workspace_path),
                "workspace_was_created": workspace_was_created,
            }

        if readme_exists and readme_validated:
            final_summary = "Run completed: README.md ya existía y fue validado correctamente."
        elif created_readme and readme_validated:
            final_summary = "Run completed: README.md no existía, fue creado y validado correctamente."
        else:
            final_summary = "Run completed."

        completed_at = utc_now_iso()
        self.run_repo.update_status(
            run_id=run.id,
            status=RunStatus.COMPLETED.value,
            completed_at=completed_at,
            summary=final_summary,
            updated_at=completed_at,
        )
        self.event_store.append(
            Event(
                id=new_id("evt"),
                event_type="run_completed",
                session_id=session.id,
                run_id=run.id,
                payload={"summary": final_summary},
            )
        )

        return {
            "session_id": session.id,
            "run_id": run.id,
            "status": "completed",
            "summary": final_summary,
            "readme_exists_initially": readme_exists,
            "readme_created": created_readme,
            "readme_validated": readme_validated,
            "workspace_root": str(workspace_path),
            "workspace_was_created": workspace_was_created,
            "items_seen": root_items,
        }
