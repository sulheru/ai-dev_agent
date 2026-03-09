from pathlib import Path


def build_context(goal: str, workspace_root: str) -> dict:
    root = Path(workspace_root).resolve()
    return {
        "goal": goal,
        "workspace_root": str(root),
        "workspace_exists": root.exists(),
        "workspace_is_dir": root.is_dir() if root.exists() else False,
    }
