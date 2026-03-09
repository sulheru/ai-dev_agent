from ai_developer.domain.enums import ObservationType


def observation_from_tool_result(tool_name: str, result_status: str, details: str) -> tuple[ObservationType, str]:
    if result_status == "completed":
        return ObservationType.SUCCESS, f"{tool_name}: {details}"
    return ObservationType.RECOVERABLE_ERROR, f"{tool_name}: {details}"
