from __future__ import annotations

from app.schemas import (
    ObservationDecision,
    RuntimeContext,
    SelectedStep,
    ToolExecutionResult,
)


class ObservationInterpreter:
    """
    Traduce un resultado técnico de tool a una observación operativa.
    """

    def interpret(
        self,
        result: ToolExecutionResult,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> ObservationDecision:
        observation_type = self._map_status_to_observation_type(result, step)
        facts = self._extract_facts(result, step)
        suggested_action = self._suggest_next_action(observation_type, step, result)
        summary = self._build_summary(result, step, observation_type)

        return ObservationDecision(
            observation_type=observation_type,
            summary=summary,
            facts=facts,
            suggested_action=suggested_action,
        )

    def _map_status_to_observation_type(
        self,
        result: ToolExecutionResult,
        step: SelectedStep,
    ) -> str:
        if result.status == "success":
            if step.intent == "validate_artifact":
                return "validation_success"
            return "success"

        if result.status == "timeout":
            return "recoverable_error"

        if result.status == "error":
            if step.intent == "validate_artifact":
                return "validation_failure"
            return "recoverable_error"

        return "warning"

    def _extract_facts(
        self,
        result: ToolExecutionResult,
        step: SelectedStep,
    ) -> dict:
        facts: dict = {
            "tool_name": result.tool_name,
            "tool_status": result.status,
            "step_intent": step.intent,
            "duration_ms": result.duration_ms,
        }

        if step.target_path:
            facts["target_path"] = step.target_path

        if result.payload:
            if "path" in result.payload:
                facts["path"] = result.payload["path"]
            if "count" in result.payload:
                facts["count"] = result.payload["count"]
            if "bytes_written" in result.payload:
                facts["bytes_written"] = result.payload["bytes_written"]
            if "size_bytes" in result.payload:
                facts["size_bytes"] = result.payload["size_bytes"]

        if result.error_code:
            facts["error_code"] = result.error_code

        return facts

    def _suggest_next_action(
        self,
        observation_type: str,
        step: SelectedStep,
        result: ToolExecutionResult,
    ) -> str:
        if observation_type == "validation_success":
            return "finish"

        if observation_type == "validation_failure":
            return "replan"

        if observation_type == "success":
            return "continue"

        if observation_type == "recoverable_error":
            if step.intent in {"inspect_workspace", "read_target_file", "find_code_pattern"}:
                return "replan"
            return "retry"

        if observation_type == "blocking_error":
            return "halt"

        return "continue"

    def _build_summary(
        self,
        result: ToolExecutionResult,
        step: SelectedStep,
        observation_type: str,
    ) -> str:
        if observation_type == "validation_success":
            return f"Validación satisfactoria del artefacto para el paso '{step.intent}'."

        if observation_type == "validation_failure":
            return (
                f"La validación del artefacto falló en el paso '{step.intent}': "
                f"{result.error_message or 'error desconocido'}"
            )

        if observation_type == "success":
            return f"La tool '{result.tool_name}' completó correctamente el paso '{step.intent}'."

        if observation_type == "recoverable_error":
            return (
                f"La tool '{result.tool_name}' produjo un error recuperable en '{step.intent}': "
                f"{result.error_message or 'sin detalle'}"
            )

        if observation_type == "blocking_error":
            return (
                f"Se detectó un error bloqueante en '{step.intent}': "
                f"{result.error_message or 'sin detalle'}"
            )

        return f"Resultado observado para el paso '{step.intent}'."
