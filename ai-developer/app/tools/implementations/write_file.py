from __future__ import annotations

from pathlib import Path
from typing import Any


class WriteFileTool:
    def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        path_value = payload["path"]
        content = payload.get("content", "")

        path = Path(path_value)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

        return {
            "path": str(path),
            "bytes_written": len(content.encode("utf-8")),
            "created": True,
        }
