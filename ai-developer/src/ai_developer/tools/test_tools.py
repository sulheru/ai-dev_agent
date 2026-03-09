from pathlib import Path

from ai_developer.common.ids import new_id
from ai_developer.domain.models import ToolExecutionRequest
from ai_developer.tools.executor import ToolExecutor


def main() -> None:
    workspace = Path("runs/demo_workspace").resolve()
    workspace.mkdir(parents=True, exist_ok=True)

    executor = ToolExecutor()

    result_1 = executor.execute(
        ToolExecutionRequest(
            run_id=new_id("run"),
            step_id=new_id("step"),
            tool_name="list_directory",
            input_payload={"path": "."},
            workspace_root=str(workspace),
            policy={},
        )
    )
    print("LIST_DIRECTORY:", result_1.model_dump())

    result_2 = executor.execute(
        ToolExecutionRequest(
            run_id=new_id("run"),
            step_id=new_id("step"),
            tool_name="write_file",
            input_payload={
                "path": "README.md",
                "content": "# Demo Workspace\n\nArchivo creado por V1.\n",
            },
            workspace_root=str(workspace),
            policy={},
        )
    )
    print("WRITE_FILE:", result_2.model_dump())

    result_3 = executor.execute(
        ToolExecutionRequest(
            run_id=new_id("run"),
            step_id=new_id("step"),
            tool_name="read_file",
            input_payload={"path": "README.md"},
            workspace_root=str(workspace),
            policy={},
        )
    )
    print("READ_FILE:", result_3.model_dump())

    result_4 = executor.execute(
        ToolExecutionRequest(
            run_id=new_id("run"),
            step_id=new_id("step"),
            tool_name="search_text",
            input_payload={"path": ".", "query": "Demo Workspace"},
            workspace_root=str(workspace),
            policy={},
        )
    )
    print("SEARCH_TEXT:", result_4.model_dump())

    result_5 = executor.execute(
        ToolExecutionRequest(
            run_id=new_id("run"),
            step_id=new_id("step"),
            tool_name="exec_shell",
            input_payload={"command": "pwd"},
            workspace_root=str(workspace),
            policy={},
        )
    )
    print("EXEC_SHELL:", result_5.model_dump())


if __name__ == "__main__":
    main()
