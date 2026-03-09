from __future__ import annotations

import uuid

from app.schemas import (
    GoalAnalysis,
    ObservationDecision,
    PlanSnapshot,
    RuntimeContext,
    TaskSnapshot,
)


class Planner:
    """
    Planner heurístico V2.

    Genera planes pequeños, explícitos y gobernables.
    No asigna tool concreta; solo intenciones operativas.
    """

    def build_initial_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        if analysis.strategy_name == "create_file":
            return self._build_create_file_plan(analysis, context)
        if analysis.strategy_name == "modify_file":
            return self._build_modify_file_plan(analysis, context)
        if analysis.strategy_name == "validate_artifact":
            return self._build_validate_plan(analysis, context)
        if analysis.strategy_name == "search_code":
            return self._build_search_plan(analysis, context)
        return self._build_inspect_plan(analysis, context)

    def replan(
        self,
        context: RuntimeContext,
        trigger: ObservationDecision,
    ) -> PlanSnapshot:
        previous_plan = context.current_plan
        version = 1
        tasks: list[TaskSnapshot] = []

        if previous_plan is not None:
            version = previous_plan.version + 1
            tasks.extend(self._clone_pending_tasks(previous_plan.tasks))

        if trigger.suggested_action == "replan":
            tasks.insert(
                0,
                TaskSnapshot(
                    task_id=self._task_id(),
                    title="Diagnosticar el problema detectado",
                    step_type="diagnose",
                    intent="diagnose_failure",
                    priority=5,
                    acceptance_hint="Identificar la causa probable del fallo",
                ),
            )

            if trigger.observation_type in {"recoverable_error", "validation_failure"}:
                tasks.append(
                    TaskSnapshot(
                        task_id=self._task_id(),
                        title="Revalidar después del diagnóstico",
                        step_type="validate",
                        intent="validate_artifact",
                        priority=90,
                        acceptance_hint="Confirmar que el artefacto cumple el objetivo",
                    ),
                )

        if not tasks:
            tasks = [
                TaskSnapshot(
                    task_id=self._task_id(),
                    title="Inspeccionar el workspace",
                    step_type="inspect",
                    intent="inspect_workspace",
                    priority=10,
                    acceptance_hint="Obtener contexto suficiente para decidir el siguiente paso",
                )
            ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=self._build_acceptance_checks(context),
            exit_conditions=self._build_exit_conditions(context),
            tasks=sorted(tasks, key=lambda t: t.priority),
            version=version,
        )

    def _build_create_file_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        target = analysis.expected_artifacts[0] if analysis.expected_artifacts else None

        tasks = [
            TaskSnapshot(
                task_id=self._task_id(),
                title="Inspeccionar el workspace",
                step_type="inspect",
                intent="inspect_workspace",
                priority=10,
                acceptance_hint="Entender la estructura del directorio de trabajo",
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Determinar la ruta objetivo",
                step_type="analyze",
                intent="decide_target_path",
                priority=20,
                expected_artifact=target,
                acceptance_hint="Elegir una ruta razonable para el archivo a crear",
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Crear el archivo requerido",
                step_type="write",
                intent="create_or_update_file",
                priority=30,
                expected_artifact=target,
                acceptance_hint="El archivo debe existir y contener el contenido esperado",
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Validar el archivo generado",
                step_type="validate",
                intent="validate_artifact",
                priority=40,
                expected_artifact=target,
                acceptance_hint="Confirmar que el artefacto cumple el objetivo",
            ),
        ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=self._build_acceptance_checks(context, artifact=target),
            exit_conditions=self._build_exit_conditions(context),
            tasks=tasks,
            version=1,
        )

    def _build_modify_file_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        target = analysis.expected_artifacts[0] if analysis.expected_artifacts else None

        tasks = [
            TaskSnapshot(
                task_id=self._task_id(),
                title="Inspeccionar el workspace",
                step_type="inspect",
                intent="inspect_workspace",
                priority=10,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Leer el archivo objetivo",
                step_type="read",
                intent="read_target_file",
                priority=20,
                expected_artifact=target,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Modificar el archivo",
                step_type="write",
                intent="create_or_update_file",
                priority=30,
                expected_artifact=target,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Validar el archivo modificado",
                step_type="validate",
                intent="validate_artifact",
                priority=40,
                expected_artifact=target,
            ),
        ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=self._build_acceptance_checks(context, artifact=target),
            exit_conditions=self._build_exit_conditions(context),
            tasks=tasks,
            version=1,
        )

    def _build_validate_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        target = analysis.expected_artifacts[0] if analysis.expected_artifacts else None

        tasks = [
            TaskSnapshot(
                task_id=self._task_id(),
                title="Inspeccionar el workspace",
                step_type="inspect",
                intent="inspect_workspace",
                priority=10,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Leer el artefacto objetivo",
                step_type="read",
                intent="read_target_file",
                priority=20,
                expected_artifact=target,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Validar el artefacto",
                step_type="validate",
                intent="validate_artifact",
                priority=30,
                expected_artifact=target,
            ),
        ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=self._build_acceptance_checks(context, artifact=target),
            exit_conditions=self._build_exit_conditions(context),
            tasks=tasks,
            version=1,
        )

    def _build_search_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        tasks = [
            TaskSnapshot(
                task_id=self._task_id(),
                title="Inspeccionar el workspace",
                step_type="inspect",
                intent="inspect_workspace",
                priority=10,
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Buscar texto o patrón relevante",
                step_type="search",
                intent="find_code_pattern",
                priority=20,
                acceptance_hint="Encontrar coincidencias relevantes en el workspace",
            ),
        ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=["Se localizan coincidencias relevantes para el objetivo"],
            exit_conditions=self._build_exit_conditions(context),
            tasks=tasks,
            version=1,
        )

    def _build_inspect_plan(
        self,
        analysis: GoalAnalysis,
        context: RuntimeContext,
    ) -> PlanSnapshot:
        tasks = [
            TaskSnapshot(
                task_id=self._task_id(),
                title="Inspeccionar el workspace",
                step_type="inspect",
                intent="inspect_workspace",
                priority=10,
                acceptance_hint="Obtener una visión útil de la estructura del proyecto",
            ),
            TaskSnapshot(
                task_id=self._task_id(),
                title="Leer archivos relevantes",
                step_type="read",
                intent="read_target_file",
                priority=20,
                acceptance_hint="Extraer contexto relevante para el objetivo",
            ),
        ]

        return PlanSnapshot(
            plan_id=self._plan_id(),
            goal_summary=context.goal,
            assumptions=self._build_assumptions(context),
            acceptance_checks=["Se obtiene contexto suficiente para responder al objetivo"],
            exit_conditions=self._build_exit_conditions(context),
            tasks=tasks,
            version=1,
        )

    def _clone_pending_tasks(self, tasks: list[TaskSnapshot]) -> list[TaskSnapshot]:
        cloned: list[TaskSnapshot] = []
        for task in tasks:
            if task.status in {"pending", "in_progress", "blocked"}:
                cloned.append(
                    TaskSnapshot(
                        task_id=self._task_id(),
                        title=task.title,
                        step_type=task.step_type,
                        intent=task.intent,
                        priority=task.priority,
                        status="pending",
                        dependencies=list(task.dependencies),
                        expected_artifact=task.expected_artifact,
                        acceptance_hint=task.acceptance_hint,
                    )
                )
        return cloned

    def _build_assumptions(self, context: RuntimeContext) -> list[str]:
        assumptions = [
            f"El workspace raíz es {context.workspace_root}",
            "Las tools disponibles operan dentro del workspace",
        ]
        if context.known_files:
            assumptions.append("Ya existe contexto parcial del workspace")
        return assumptions

    def _build_acceptance_checks(self, context: RuntimeContext, artifact: str | None = None) -> list[str]:
        checks = []
        if artifact:
            checks.append(f"El artefacto esperado existe o es accesible: {artifact}")
        checks.append("La validación final no reporta error bloqueante")
        return checks

    def _build_exit_conditions(self, context: RuntimeContext) -> list[str]:
        return [
            "El objetivo mínimo del run ha sido satisfecho",
            "La validación final ha sido satisfactoria",
            "Se detecta un bloqueo no recuperable",
        ]

    @staticmethod
    def _plan_id() -> str:
        return f"plan_{uuid.uuid4().hex[:12]}"

    @staticmethod
    def _task_id() -> str:
        return f"task_{uuid.uuid4().hex[:12]}"
