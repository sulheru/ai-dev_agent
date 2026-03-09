from __future__ import annotations

from app.schemas import RuntimeContext, SelectedStep, TaskSnapshot


class StepSelector:
    """
    Convierte el plan actual en una decisión operativa inmediata.
    No decide tool; solo el siguiente paso lógico.
    """

    def select_next_step(self, context: RuntimeContext) -> SelectedStep:
        task = self._select_pending_task(context)
        if task is not None:
            return self._build_step_from_task(task, context)

        return self._fallback_diagnostic_step(context)

    def _select_pending_task(self, context: RuntimeContext) -> TaskSnapshot | None:
        plan = context.current_plan
        if plan is None:
            return None

        pending_tasks = [
            task for task in sorted(plan.tasks, key=lambda t: t.priority)
            if task.status in {"pending", "in_progress", "blocked"}
        ]
        if not pending_tasks:
            return None

        for task in pending_tasks:
            if self._dependencies_satisfied(task, plan.tasks):
                return task

        return pending_tasks[0]

    def _dependencies_satisfied(self, task: TaskSnapshot, all_tasks: list[TaskSnapshot]) -> bool:
        if not task.dependencies:
            return True

        task_map = {t.task_id: t for t in all_tasks}
        for dep_id in task.dependencies:
            dep = task_map.get(dep_id)
            if dep is None:
                continue
            if dep.status != "done":
                return False
        return True

    def _build_step_from_task(self, task: TaskSnapshot, context: RuntimeContext) -> SelectedStep:
        if task.intent == "inspect_workspace":
            return SelectedStep(
                intent="inspect_workspace",
                step_type="inspect",
                rationale="Necesitamos contexto del workspace antes de decidir acciones posteriores",
                expected_outcome="Listado útil de archivos y estructura básica",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "decide_target_path":
            return SelectedStep(
                intent="decide_target_path",
                step_type="analyze",
                rationale="Debemos inferir una ruta razonable para el artefacto objetivo",
                target_path=task.expected_artifact,
                expected_outcome="Ruta objetivo definida dentro del workspace",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "read_target_file":
            target_path = task.expected_artifact or self._best_known_file(context)
            return SelectedStep(
                intent="read_target_file",
                step_type="read",
                rationale="Necesitamos inspeccionar el archivo relevante para seguir",
                target_path=target_path,
                expected_outcome="Contenido del archivo objetivo disponible para análisis",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "create_or_update_file":
            target_path = task.expected_artifact or self._default_target_path(context)
            return SelectedStep(
                intent="create_or_update_file",
                step_type="write",
                rationale="El objetivo requiere crear o modificar un archivo concreto",
                target_path=target_path,
                expected_outcome="Archivo escrito con contenido coherente con el goal",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "find_code_pattern":
            return SelectedStep(
                intent="find_code_pattern",
                step_type="search",
                rationale="Debemos localizar texto o patrones relevantes dentro del workspace",
                search_query=context.goal,
                expected_outcome="Coincidencias relevantes encontradas",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "validate_artifact":
            target_path = task.expected_artifact or self._best_known_file(context)
            return SelectedStep(
                intent="validate_artifact",
                step_type="validate",
                rationale="Necesitamos confirmar que el artefacto satisface el objetivo",
                target_path=target_path,
                expected_outcome="Validación final satisfactoria",
                acceptance_hint=task.acceptance_hint,
            )

        if task.intent == "diagnose_failure":
            return SelectedStep(
                intent="diagnose_failure",
                step_type="diagnose",
                rationale="Se detectó un fallo y necesitamos contexto adicional antes de continuar",
                expected_outcome="Causa probable del fallo identificada",
                acceptance_hint=task.acceptance_hint,
            )

        return SelectedStep(
            intent=task.intent,
            step_type=task.step_type,
            rationale=f"Ejecutar tarea pendiente: {task.title}",
            target_path=task.expected_artifact,
            expected_outcome=task.acceptance_hint,
            acceptance_hint=task.acceptance_hint,
        )

    def _fallback_diagnostic_step(self, context: RuntimeContext) -> SelectedStep:
        if not context.known_files:
            return SelectedStep(
                intent="inspect_workspace",
                step_type="inspect",
                rationale="No hay plan activo ni contexto suficiente; empezamos inspeccionando",
                expected_outcome="Visión mínima del workspace",
                acceptance_hint="Obtener contexto suficiente para planificar",
            )

        return SelectedStep(
            intent="read_target_file",
            step_type="read",
            rationale="No hay tareas pendientes claras; leeremos un archivo conocido para recuperar contexto",
            target_path=self._best_known_file(context),
            expected_outcome="Recuperar contexto útil para replantear el run",
            acceptance_hint="Extraer contexto operativo",
        )

    def _best_known_file(self, context: RuntimeContext) -> str | None:
        if not context.known_files:
            return None

        preferred_names = ["README.md", "main.py", "app/main.py", "pyproject.toml"]
        for preferred in preferred_names:
            if preferred in context.known_files:
                return preferred

        return context.known_files[0]

    def _default_target_path(self, context: RuntimeContext) -> str:
        goal_lower = context.goal.lower()
        if "readme" in goal_lower:
            return "README.md"
        if "script" in goal_lower:
            return "generated_script.py"
        return "generated_output.txt"
