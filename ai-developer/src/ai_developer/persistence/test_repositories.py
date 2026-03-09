from ai_developer.common.ids import new_id
from ai_developer.domain.enums import (
    MessageRole,
    MessageType,
    ObservationType,
    RunStatus,
    SessionStatus,
    StepStatus,
    StepType,
    ToolCallStatus,
)
from ai_developer.domain.models import (
    ConversationMessage,
    Observation,
    Plan,
    Run,
    Session,
    Step,
    ToolCall,
)
from ai_developer.persistence.repositories import (
    MessageRepository,
    ObservationRepository,
    PlanRepository,
    RunRepository,
    SessionRepository,
    StepRepository,
    ToolCallRepository,
)


def main() -> None:
    session_repo = SessionRepository()
    message_repo = MessageRepository()
    run_repo = RunRepository()
    plan_repo = PlanRepository()
    step_repo = StepRepository()
    tool_call_repo = ToolCallRepository()
    observation_repo = ObservationRepository()

    session = Session(id=new_id("sess"), status=SessionStatus.ACTIVE)
    session_repo.create(session)

    run = Run(
        id=new_id("run"),
        session_id=session.id,
        goal="Asegurar README.md",
        status=RunStatus.PENDING,
        workspace_root="/tmp/demo_workspace",
    )
    run_repo.create(run)

    message = ConversationMessage(
        id=new_id("msg"),
        session_id=session.id,
        run_id=run.id,
        role=MessageRole.USER,
        message_type=MessageType.USER_MESSAGE,
        content="Asegura que exista README.md",
    )
    message_repo.create(message)

    plan = Plan(
        id=new_id("plan"),
        run_id=run.id,
        version=1,
        plan_text="1. Listar directorio\n2. Crear README si no existe\n3. Resumir",
    )
    plan_repo.create(plan)

    step = Step(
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
    step_repo.create(step)

    tool_call = ToolCall(
        id=new_id("tc"),
        run_id=run.id,
        step_id=step.id,
        tool_name="list_directory",
        status=ToolCallStatus.PENDING,
        input_payload={"path": "."},
    )
    tool_call_repo.create(tool_call)

    observation = Observation(
        id=new_id("obs"),
        run_id=run.id,
        step_id=step.id,
        observation_type=ObservationType.SUCCESS,
        content="Persistencia mínima validada correctamente.",
    )
    observation_repo.create(observation)

    print("Session:", session_repo.get(session.id))
    print("Run:", run_repo.get(run.id))
    print("OK: repositories smoke test completed.")


if __name__ == "__main__":
    main()
