from __future__ import annotations

import re

from app.schemas import GoalAnalysis, RuntimeContext


class GoalInterpreter:
    def interpret(self, goal: str, context: RuntimeContext) -> GoalAnalysis:
        normalized_goal = self._normalize(goal)
        goal_type = self._classify_goal_type(normalized_goal)
        strategy_name = self._choose_strategy(goal_type)
        expected_artifacts = self._extract_expected_artifacts(goal)
        risk_flags = self._extract_risk_flags(normalized_goal, context)

        return GoalAnalysis(
            goal_type=goal_type,
            strategy_name=strategy_name,
            expected_artifacts=expected_artifacts,
            risk_flags=risk_flags,
        )

    def _normalize(self, goal: str) -> str:
        return " ".join(goal.strip().lower().split())

    def _classify_goal_type(self, goal: str) -> str:
        create_file_patterns = [
            r"\bcrear\b",
            r"\bgenerar\b",
            r"\bescribir\b",
            r"\bcreate\b",
            r"\bwrite\b",
            r"\bnew file\b",
            r"\bscript\b",
            r"\breadme\.md\b",
            r"\barchivo\b",
        ]
        modify_file_patterns = [
            r"\bmodificar\b",
            r"\bactualizar\b",
            r"\beditar\b",
            r"\bupdate\b",
            r"\bmodify\b",
            r"\brefactor\b",
            r"\bpatch\b",
        ]
        validate_patterns = [
            r"\bvalidar\b",
            r"\bverificar\b",
            r"\bprobar\b",
            r"\btest\b",
            r"\bejecutar\b",
            r"\brun\b",
            r"\bcheck\b",
        ]
        inspect_patterns = [
            r"\binspeccionar\b",
            r"\brevisar\b",
            r"\bexplorar\b",
            r"\banalizar\b",
            r"\bstructure\b",
            r"\bworkspace\b",
            r"\bdirectorio\b",
            r"\brepositorio\b",
        ]
        search_patterns = [
            r"\bbuscar\b",
            r"\blocalizar\b",
            r"\bencontrar\b",
            r"\bsearch\b",
            r"\bfind\b",
            r"\bpattern\b",
            r"\btexto\b",
        ]

        if self._matches_any(goal, modify_file_patterns):
            return "modify_file"
        if self._matches_any(goal, create_file_patterns):
            return "create_file"
        if self._matches_any(goal, search_patterns):
            return "search_code"
        if self._matches_any(goal, validate_patterns):
            return "validate_artifact"
        if self._matches_any(goal, inspect_patterns):
            return "inspect_repo"

        return "inspect_repo"

    def _choose_strategy(self, goal_type: str) -> str:
        mapping = {
            "create_file": "create_file",
            "modify_file": "modify_file",
            "inspect_repo": "inspect_workspace",
            "validate_artifact": "validate_artifact",
            "search_code": "search_code",
        }
        return mapping.get(goal_type, "inspect_workspace")

    def _extract_expected_artifacts(self, goal: str) -> list[str]:
        artifacts: list[str] = []

        path_candidates = re.findall(
            r"\b[\w\-/]+\.(?:py|md|txt|json|yaml|yml|toml|ini|sh)\b",
            goal,
            flags=re.IGNORECASE,
        )

        for candidate in path_candidates:
            normalized = self._normalize_artifact_name(candidate)
            if normalized not in artifacts:
                artifacts.append(normalized)

        if re.search(r"\breadme(?:\.md)?\b", goal, flags=re.IGNORECASE):
            if "README.md" not in artifacts:
                artifacts.insert(0, "README.md")

        if re.search(r"\bscript\b", goal, flags=re.IGNORECASE):
            if not any(a.endswith(".py") or a.endswith(".sh") for a in artifacts):
                artifacts.append("generated_script.py")

        return artifacts

    def _normalize_artifact_name(self, artifact: str) -> str:
        if artifact.lower() == "readme.md":
            return "README.md"
        return artifact

    def _extract_risk_flags(self, goal: str, context: RuntimeContext) -> list[str]:
        flags: list[str] = []

        if any(token in goal for token in ["rm ", "sudo", "delete", "eliminar", "borrar"]):
            flags.append("destructive_operation_hint")

        if any(token in goal for token in ["shell", "bash", "comando", "command", "terminal"]):
            flags.append("shell_execution_possible")

        if any(token in goal for token in ["outside workspace", "fuera del workspace", "/etc/", "/usr/"]):
            flags.append("path_boundary_risk")

        if not context.workspace_root:
            flags.append("missing_workspace_root")

        return flags

    @staticmethod
    def _matches_any(text: str, patterns: list[str]) -> bool:
        return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)
