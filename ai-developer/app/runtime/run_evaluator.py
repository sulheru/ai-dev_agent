from __future__ import annotations

from app.schemas import ObservationDecision, RunDecision, RuntimeContext


class RunEvaluator:
    """
    Decide si el run continúa, reintenta, replanifica o termina.
    """

    def evaluate(
        self,
        context: RuntimeContext,
        observation: ObservationDecision,
    ) -> RunDecision:
        if observation.suggested_action == "finish":
            return RunDecision(
                action="finish",
                reason="La observación indica que el objetivo mínimo ha sido satisfecho.",
                run_status="completed",
            )

        if observation.suggested_action == "replan":
            return RunDecision(
                action="replan",
                reason="La observación recomienda replanificar.",
                run_status="running",
            )

        if observation.suggested_action == "retry":
            return RunDecision(
                action="retry",
                reason="La observación sugiere reintentar o continuar con corrección.",
                run_status="running",
            )

        if observation.suggested_action == "halt":
            return RunDecision(
                action="halt",
                reason="La observación indica un bloqueo no recuperable.",
                run_status="failed",
            )

        if self._acceptance_checks_passed(context, observation):
            return RunDecision(
                action="finish",
                reason="Los acceptance checks mínimos parecen satisfechos.",
                run_status="completed",
            )

        return RunDecision(
            action="continue",
            reason="El run puede continuar con el siguiente paso.",
            run_status="running",
        )

    def _acceptance_checks_passed(
        self,
        context: RuntimeContext,
        observation: ObservationDecision,
    ) -> bool:
        if observation.observation_type == "validation_success":
            return True

        plan = context.current_plan
        if plan is None:
            return False

        if observation.observation_type != "success":
            return False

        facts = observation.facts
        if facts.get("step_intent") == "create_or_update_file" and facts.get("bytes_written", 0) > 0:
            return False

        return False
