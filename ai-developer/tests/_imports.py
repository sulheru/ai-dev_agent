from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path


def ensure_project_paths() -> Path:
    project_root = Path(__file__).resolve().parents[1]
    candidates = [
        project_root,
        project_root / "src",
        project_root / "app",
    ]
    for path in candidates:
        if path.exists():
            path_str = str(path)
            if path_str not in sys.path:
                sys.path.insert(0, path_str)
    return project_root


def import_first(candidates: list[tuple[str, str]]):
    ensure_project_paths()
    errors = []
    for module_name, attr_name in candidates:
        try:
            module = import_module(module_name)
            return getattr(module, attr_name)
        except Exception as exc:
            errors.append(f"{module_name}:{attr_name} -> {exc!r}")
    joined = "\n".join(errors)
    raise RuntimeError(f"No se pudo resolver ningún import candidato:\n{joined}")
