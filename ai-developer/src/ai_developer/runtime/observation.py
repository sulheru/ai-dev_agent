from ai_developer.domain.enums import ObservationType, ToolExecutionStatus


def _normalize_tool_status(result_status: str | ToolExecutionStatus) -> ToolExecutionStatus:
    if isinstance(result_status, ToolExecutionStatus):
        return result_status
    try:
        return ToolExecutionStatus(result_status)
    except ValueError:
        return ToolExecutionStatus.FAILED


def observation_from_tool_result(
    tool_name: str,
    result_status: str | ToolExecutionStatus,
    details: str,
) -> tuple[ObservationType, str]:
    status = _normalize_tool_status(result_status)

    if status == ToolExecutionStatus.COMPLETED:
        obs_type = ObservationType.SUCCESS
    elif status == ToolExecutionStatus.BLOCKED:
        obs_type = ObservationType.BLOCKING_ERROR
    elif status == ToolExecutionStatus.TIMED_OUT:
        obs_type = ObservationType.RECOVERABLE_ERROR
    else:
        obs_type = ObservationType.RECOVERABLE_ERROR

    return obs_type, f"{tool_name}: {details}"
