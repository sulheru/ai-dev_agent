from datetime import datetime, timezone

from ai_developer.domain.enums import ObservationType, ToolCallStatus, ToolExecutionStatus
from ai_developer.domain.models import ToolExecutionResult
from ai_developer.runtime.observation import observation_from_tool_result


def test_tool_execution_result_uses_closed_status_enum():
    result = ToolExecutionResult(
        status="blocked",
        tool_name="exec_shell",
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
        duration_ms=12,
        output_payload={},
        error_info="command blocked",
    )
    assert result.status == ToolExecutionStatus.BLOCKED


def test_tool_call_status_includes_timed_out():
    assert ToolCallStatus.TIMED_OUT.value == "timed_out"


def test_observation_from_tool_result_maps_blocked_to_blocking_error():
    obs_type, text = observation_from_tool_result("exec_shell", "blocked", "comando rechazado")
    assert obs_type == ObservationType.BLOCKING_ERROR
    assert "exec_shell" in text


def test_observation_from_tool_result_maps_timed_out_to_recoverable_error():
    obs_type, _ = observation_from_tool_result("exec_shell", "timed_out", "timeout")
    assert obs_type == ObservationType.RECOVERABLE_ERROR


def test_observation_from_tool_result_maps_completed_to_success():
    obs_type, _ = observation_from_tool_result("list_directory", "completed", "ok")
    assert obs_type == ObservationType.SUCCESS
