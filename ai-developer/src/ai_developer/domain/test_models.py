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
    Run,
    Session,
    Step,
    ToolCall,
)


def main() -> None:
    session = Session(
        id=new_id("sess"),
        status=SessionStatus.ACTIVE,
    )

    run = Run(
        id=new_id("run"),
        session_id=session.id,
        goal="crear README mínimo",
        status=RunStatus.PENDING,
        workspace_root="/tmp/demo_workspace",
    )

    step = Step(
        id=new_id("step"),
        run_id=run.id,
        step_index=1,
        title="Listar directorio",
        step_type=StepType.TOOL_EXECUTION,
        status=StepStatus.PENDING,
        tool_name="list_directory",
    )

    tool_call = ToolCall(
        id=new_id("tc"),
        run_id=run.id,
        step_id=step.id,
        tool_name="list_directory",
        status=ToolCallStatus.PENDING,
        input_payload={"path": "."},
    )

    observation = Observation(
        id=new_id("obs"),
        run_id=run.id,
        step_id=step.id,
        observation_type=ObservationType.SUCCESS,
        content="El directorio raíz fue listado correctamente.",
    )

    message = ConversationMessage(
        id=new_id("msg"),
        session_id=session.id,
        run_id=run.id,
        role=MessageRole.USER,
        message_type=MessageType.USER_MESSAGE,
        content="Asegura que exista README.md",
    )

    print(session.model_dump())
    print(run.model_dump())
    print(step.model_dump())
    print(tool_call.model_dump())
    print(observation.model_dump())
    print(message.model_dump())


if __name__ == "__main__":
    main()
