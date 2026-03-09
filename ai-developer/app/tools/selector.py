from __future__ import annotations

from app.schemas import RuntimeContext, SelectedStep, SelectedToolCallPlan


class ToolSelector:
    """
    Decide qué tool usar para un SelectedStep.

    En V2 inicial usamos reglas explícitas y trazables.
    """

    def select_tool(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        if step.intent == "inspect_workspace":
            return self._select_for_inspect(step, context)

        if step.intent == "read_target_file":
            return self._select_for_read(step, context)

        if step.intent == "create_or_update_file":
            return self._select_for_write(step, context)

        if step.intent == "find_code_pattern":
            return self._select_for_search(step, context)

        if step.intent == "validate_artifact":
            return self._select_for_validate(step, context)

        if step.intent == "diagnose_failure":
            return self._select_for_diagnose(step, context)

        if step.intent == "decide_target_path":
            return self._select_for_inspect(step, context)

        return self._select_for_inspect(step, context)

    def _select_for_inspect(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        return SelectedToolCallPlan(
            tool_name="list_directory",
            payload={
                "path": ".",
                "recursive": False,
            },
            rationale="Para inspeccionar el workspace, primero necesitamos listar su contenido",
            safety_level="low",
        )

    def _select_for_read(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        target_path = step.target_path or self._fallback_known_file(context)

        return SelectedToolCallPlan(
            tool_name="read_file",
            payload={
                "path": target_path,
            },
            rationale="Leer el archivo objetivo aporta contexto concreto para continuar",
            safety_level="low",
        )

    def _select_for_write(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        target_path = step.target_path or self._infer_target_path(context)
        content = self._build_initial_content(step, context, target_path)

        return SelectedToolCallPlan(
            tool_name="write_file",
            payload={
                "path": target_path,
                "content": content,
            },
            rationale="La acción actual requiere materializar un archivo en el workspace",
            safety_level="medium",
        )

    def _select_for_search(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        query = step.search_query or context.goal

        return SelectedToolCallPlan(
            tool_name="search_text",
            payload={
                "path": ".",
                "query": query,
            },
            rationale="Debemos encontrar texto o patrones relevantes en el workspace",
            safety_level="low",
        )

    def _select_for_validate(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        target_path = step.target_path or self._infer_target_path(context)

        return SelectedToolCallPlan(
            tool_name="read_file",
            payload={
                "path": target_path,
            },
            rationale="La validación mínima inicial consiste en comprobar que el artefacto existe y es legible",
            safety_level="low",
        )

    def _select_for_diagnose(
        self,
        step: SelectedStep,
        context: RuntimeContext,
    ) -> SelectedToolCallPlan:
        return SelectedToolCallPlan(
            tool_name="list_directory",
            payload={
                "path": ".",
                "recursive": True,
            },
            rationale="Ante un fallo, ampliar la inspección del workspace ayuda a diagnosticar",
            safety_level="low",
        )

    def _fallback_known_file(self, context: RuntimeContext) -> str:
        if context.known_files:
            return context.known_files[0]
        return "README.md"

    def _infer_target_path(self, context: RuntimeContext) -> str:
        goal_lower = context.goal.lower()

        if "readme" in goal_lower:
            return "README.md"
        if "script" in goal_lower and "python" in goal_lower:
            return "generated_script.py"
        if "script" in goal_lower and "bash" in goal_lower:
            return "generated_script.sh"
        if "json" in goal_lower:
            return "output.json"
        return "generated_output.txt"

    def _build_initial_content(
        self,
        step: SelectedStep,
        context: RuntimeContext,
        target_path: str,
    ) -> str:
        goal_lower = context.goal.lower()

        if target_path.endswith(".md"):
            return (
                "# Generated Artifact\n\n"
                f"Goal: {context.goal}\n"
            )

        if target_path.endswith(".py"):
            if "listar" in goal_lower or "list" in goal_lower:
                return (
                    "from pathlib import Path\n\n"
                    "for item in Path('.').iterdir():\n"
                    "    print(item.name)\n"
                )
            return (
                "def main() -> None:\n"
                "    print('generated script')\n\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )

        if target_path.endswith(".sh"):
            return (
                "#!/usr/bin/env bash\n"
                "echo 'generated script'\n"
            )

        if target_path.endswith(".json"):
            return '{\n  "goal": ' + repr(context.goal).replace("'", '"') + "\n}\n"

        return f"Generated output for goal: {context.goal}\n"
