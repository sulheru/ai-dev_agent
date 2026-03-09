from __future__ import annotations

from pathlib import Path

from app.schemas import PolicyDecision, RuntimeContext, SelectedToolCallPlan


class PolicyGate:
    """
    Política mínima V2.

    Reglas actuales:
    - toda ruta debe quedar dentro del workspace_root
    - no se permite tool desconocida
    - write_file requiere path válido
    - read_file requiere path válido
    - list_directory/search_text validan path si existe
    """

    def check(
        self,
        tool_plan: SelectedToolCallPlan,
        context: RuntimeContext,
    ) -> PolicyDecision:
        tool_name = tool_plan.tool_name
        payload = dict(tool_plan.payload)

        if tool_name not in {"list_directory", "read_file", "write_file", "search_text"}:
            return PolicyDecision(
                allowed=False,
                reason=f"Tool not allowed by policy: {tool_name}",
                normalized_payload={},
                restrictions=["unknown_tool"],
            )

        path_fields = self._path_fields_for_tool(tool_name)
        normalized_payload = dict(payload)

        for field in path_fields:
            raw_value = normalized_payload.get(field)
            if raw_value is None:
                return PolicyDecision(
                    allowed=False,
                    reason=f"Missing required path field '{field}' for tool '{tool_name}'",
                    normalized_payload={},
                    restrictions=["missing_path_field"],
                )

            normalized_path = self._normalize_path(raw_value, context)
            if not self._is_inside_workspace(normalized_path, context.workspace_root):
                return PolicyDecision(
                    allowed=False,
                    reason=f"Path outside workspace boundary: {raw_value}",
                    normalized_payload={},
                    restrictions=["path_outside_workspace"],
                )

            normalized_payload[field] = self._to_workspace_relative_or_dot(
                normalized_path,
                context.workspace_root,
            )

        if tool_name == "write_file":
            if "content" not in normalized_payload:
                return PolicyDecision(
                    allowed=False,
                    reason="write_file requires 'content'",
                    normalized_payload={},
                    restrictions=["missing_content"],
                )

        if tool_name == "search_text":
            query = normalized_payload.get("query")
            if not query or not str(query).strip():
                return PolicyDecision(
                    allowed=False,
                    reason="search_text requires non-empty 'query'",
                    normalized_payload={},
                    restrictions=["missing_query"],
                )

        return PolicyDecision(
            allowed=True,
            reason="Tool call allowed by default workspace policy",
            normalized_payload=normalized_payload,
            restrictions=[],
        )

    def _path_fields_for_tool(self, tool_name: str) -> list[str]:
        mapping = {
            "list_directory": ["path"],
            "read_file": ["path"],
            "write_file": ["path"],
            "search_text": ["path"],
        }
        return mapping.get(tool_name, [])

    def _normalize_path(self, raw_value: str, context: RuntimeContext) -> Path:
        path = Path(raw_value)
        workspace_root = Path(context.workspace_root).resolve()

        if path.is_absolute():
            return path.resolve()

        if raw_value == ".":
            return workspace_root

        return (workspace_root / path).resolve()

    def _is_inside_workspace(self, candidate: Path, workspace_root: str) -> bool:
        root = Path(workspace_root).resolve()
        try:
            candidate.relative_to(root)
            return True
        except ValueError:
            return candidate == root

    def _to_workspace_relative_or_dot(self, candidate: Path, workspace_root: str) -> str:
        root = Path(workspace_root).resolve()
        if candidate == root:
            return "."
        return str(candidate.relative_to(root))
