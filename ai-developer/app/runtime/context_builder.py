from __future__ import annotations

from pathlib import Path

from app.schemas import RuntimeContext


class ContextBuilder:
    """
    Builder mínimo de contexto para V2.

    Por ahora trabaja sobre el estado ya existente del run y complementa
    el contexto con información básica del workspace.
    Más adelante podrá leer repositorios, steps persistidos y eventos.
    """

    def build(
        self,
        *,
        session_id: str,
        run_id: str,
        goal: str,
        workspace_root: str,
        current_plan=None,
        recent_steps=None,
        recent_tool_calls=None,
        recent_observations=None,
        constraints=None,
        policy_profile: str = "default",
    ) -> RuntimeContext:
        known_files = self._collect_known_files(workspace_root)

        return RuntimeContext(
            session_id=session_id,
            run_id=run_id,
            goal=goal,
            workspace_root=workspace_root,
            current_plan=current_plan,
            recent_steps=recent_steps or [],
            recent_tool_calls=recent_tool_calls or [],
            recent_observations=recent_observations or [],
            known_files=known_files,
            constraints=constraints or {},
            policy_profile=policy_profile,
        )

    def refresh(self, context: RuntimeContext) -> RuntimeContext:
        return RuntimeContext(
            session_id=context.session_id,
            run_id=context.run_id,
            goal=context.goal,
            workspace_root=context.workspace_root,
            current_plan=context.current_plan,
            recent_steps=list(context.recent_steps),
            recent_tool_calls=list(context.recent_tool_calls),
            recent_observations=list(context.recent_observations),
            known_files=self._collect_known_files(context.workspace_root),
            constraints=dict(context.constraints),
            policy_profile=context.policy_profile,
        )

    def _collect_known_files(self, workspace_root: str) -> list[str]:
        root = Path(workspace_root)
        if not root.exists() or not root.is_dir():
            return []

        files: list[str] = []
        for path in sorted(root.rglob("*")):
            if path.is_file():
                files.append(str(path.relative_to(root)))

        return files
