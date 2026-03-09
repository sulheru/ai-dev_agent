from __future__ import annotations

from pathlib import Path
from typing import Any


class ListDirectoryTool:
    def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        path_value = payload.get("path", ".")
        recursive = bool(payload.get("recursive", False))

        root = Path(path_value)
        if not root.exists():
            raise FileNotFoundError(f"Path does not exist: {path_value}")
        if not root.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {path_value}")

        if recursive:
            items = sorted(root.rglob("*"))
        else:
            items = sorted(root.iterdir())

        entries = []
        for item in items:
            entries.append(
                {
                    "path": str(item),
                    "name": item.name,
                    "is_dir": item.is_dir(),
                }
            )

        return {
            "path": str(root),
            "recursive": recursive,
            "entries": entries,
            "count": len(entries),
        }
