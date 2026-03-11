from __future__ import annotations

from datetime import datetime, timezone
from importlib import import_module

from ai_developer.domain.enums import ToolExecutionStatus
from ai_developer.domain.models import ToolExecutionRequest, ToolExecutionResult
from ai_developer.tools.shell_safety import ShellPolicyError


MODULE_BY_TOOL = {
    "list_directory": "ai_developer.tools.builtin.list_directory",
    "write_file": "ai_developer.tools.builtin.write_file",
    "read_file": "ai_developer.tools.builtin.read_file",
    "search_text": "ai_developer.tools.builtin.search_text",
    "exec_shell": "ai_developer.tools.builtin.exec_shell",
}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _normalize_result_status(raw_status: object) -> ToolExecutionStatus:
    if isinstance(raw_status, ToolExecutionStatus):
        return raw_status
    try:
        return ToolExecutionStatus(str(raw_status))
    except ValueError:
        return ToolExecutionStatus.COMPLETED


class ToolExecutor:
    def execute(self, request: ToolExecutionRequest) -> ToolExecutionResult:
        started_at = _utc_now()

        try:
            module_name = MODULE_BY_TOOL[request.tool_name]
            module = import_module(module_name)
            output = module.run(request.workspace_root, request.input_payload)
            finished_at = _utc_now()

            result_status = _normalize_result_status(output.get("status", ToolExecutionStatus.COMPLETED.value))

            return ToolExecutionResult(
                status=result_status,
                tool_name=request.tool_name,
                started_at=started_at,
                finished_at=finished_at,
                duration_ms=int((finished_at - started_at).total_seconds() * 1000),
                output_payload=output,
                error_info=None,
            )

        except ShellPolicyError as exc:
            finished_at = _utc_now()

            return ToolExecutionResult(
                status=ToolExecutionStatus.BLOCKED,
                tool_name=request.tool_name,
                started_at=started_at,
                finished_at=finished_at,
                duration_ms=int((finished_at - started_at).total_seconds() * 1000),
                output_payload={},
                error_info=str(exc),
            )

        except Exception as exc:
            finished_at = _utc_now()

            return ToolExecutionResult(
                status=ToolExecutionStatus.FAILED,
                tool_name=request.tool_name,
                started_at=started_at,
                finished_at=finished_at,
                duration_ms=int((finished_at - started_at).total_seconds() * 1000),
                output_payload={},
                error_info=str(exc),
            )
