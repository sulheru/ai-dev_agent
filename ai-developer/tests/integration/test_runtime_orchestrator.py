from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from tests._imports import import_first


def _get_runtime_controller():
    return import_first(
        [
            ("src.ai_developer.runtime.controller", "RuntimeController"),
            ("ai_developer.runtime.controller", "RuntimeController"),
        ]
    )


def _run_status(result):
    if isinstance(result, dict):
        return result.get("status")
    if hasattr(result, "status"):
        return result.status
    return None


def _find_public_entrypoint(controller):
    candidate_names = [
        "run_goal",
        "run",
        "execute",
        "execute_goal",
        "start_run",
        "handle_goal",
        "process_goal",
    ]
    for name in candidate_names:
        if hasattr(controller, name):
            return name, getattr(controller, name)
    return None, None


@pytest.mark.xfail(
    reason="RuntimeController aún no expone una fachada pública estable de una sola llamada",
    strict=False,
)
def test_runtime_completes_simple_create_readme_goal(tmp_workspace: Path, test_env):
    RuntimeController = _get_runtime_controller()
    controller = RuntimeController()

    method_name, method = _find_public_entrypoint(controller)
    if method is None:
        pytest.xfail("No existe método público one-shot en RuntimeController")

    goal = "Crear README.md en el workspace y validarlo"
    sig = inspect.signature(method)
    kwargs = {}

    for param_name in sig.parameters:
        if param_name == "goal":
            kwargs["goal"] = goal
        elif param_name == "workspace_root":
            kwargs["workspace_root"] = str(tmp_workspace)
        elif param_name == "context":
            kwargs["context"] = {"workspace_root": str(tmp_workspace)}
        elif param_name == "run_context":
            kwargs["run_context"] = {"workspace_root": str(tmp_workspace)}

    result = method(**kwargs)
    status = _run_status(result)
    assert status in {"completed", "success", None}

    readme_path = tmp_workspace / "README.md"
    assert readme_path.exists(), f"{method_name} debería crear README.md"
    assert readme_path.read_text(encoding="utf-8").strip() != ""
