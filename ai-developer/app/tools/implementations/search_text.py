from __future__ import annotations

from pathlib import Path
from typing import Any


class SearchTextTool:
    def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        path_value = payload.get("path", ".")
        query = payload["query"]

        root = Path(path_value)
        if not root.exists():
            raise FileNotFoundError(f"Path does not exist: {path_value}")

        matches: list[dict[str, Any]] = []

        for file_path in sorted(root.rglob("*")):
            if not file_path.is_file():
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
            except Exception:
                continue

            lines = content.splitlines()
            for idx, line in enumerate(lines, start=1):
                if query.lower() in line.lower():
                    matches.append(
                        {
                            "path": str(file_path),
                            "line_number": idx,
                            "line": line,
                        }
                    )

        return {
            "path": str(root),
            "query": query,
            "matches": matches,
            "count": len(matches),
        }
