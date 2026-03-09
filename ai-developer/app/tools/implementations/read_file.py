from __future__ import annotations

from pathlib import Path
from typing import Any


class ReadFileTool:
    def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        path_value = payload["path"]
        path = Path(path_value)

        if not path.exists():
            raise FileNotFoundError(f"File does not exist: {path_value}")
        if not path.is_file():
            raise IsADirectoryError(f"Path is not a file: {path_value}")

        content = path.read_text(encoding="utf-8")

        return {
            "path": str(path),
            "content": content,
            "size_bytes": len(content.encode("utf-8")),
        }
