from __future__ import annotations

from typing import Any

from app.schemas import ToolSpec
from app.tools.implementations.list_directory import ListDirectoryTool
from app.tools.implementations.read_file import ReadFileTool
from app.tools.implementations.search_text import SearchTextTool
from app.tools.implementations.write_file import WriteFileTool


class ToolRegistry:
    def __init__(self) -> None:
        self._specs: dict[str, ToolSpec] = {}
        self._impls: dict[str, Any] = {}
        self._register_defaults()

    def register(self, spec: ToolSpec, tool_impl: Any) -> None:
        self._specs[spec.name] = spec
        self._impls[spec.name] = tool_impl

    def get_spec(self, name: str) -> ToolSpec:
        try:
            return self._specs[name]
        except KeyError as exc:
            raise KeyError(f"Tool spec not found: {name}") from exc

    def get_impl(self, name: str) -> Any:
        try:
            return self._impls[name]
        except KeyError as exc:
            raise KeyError(f"Tool implementation not found: {name}") from exc

    def list_available(self) -> list[ToolSpec]:
        return list(self._specs.values())

    def _register_defaults(self) -> None:
        self.register(
            ToolSpec(
                name="list_directory",
                category="filesystem",
                description="List files and directories",
                input_schema={"path": "str", "recursive": "bool"},
                output_schema={"entries": "list"},
                safety_level="low",
                timeout_seconds=5,
                tags=["inspect", "filesystem"],
            ),
            ListDirectoryTool(),
        )

        self.register(
            ToolSpec(
                name="read_file",
                category="filesystem",
                description="Read a text file",
                input_schema={"path": "str"},
                output_schema={"content": "str"},
                safety_level="low",
                timeout_seconds=5,
                tags=["read", "filesystem"],
            ),
            ReadFileTool(),
        )

        self.register(
            ToolSpec(
                name="write_file",
                category="filesystem",
                description="Write a text file",
                input_schema={"path": "str", "content": "str"},
                output_schema={"path": "str", "bytes_written": "int"},
                safety_level="medium",
                timeout_seconds=5,
                tags=["write", "filesystem"],
            ),
            WriteFileTool(),
        )

        self.register(
            ToolSpec(
                name="search_text",
                category="filesystem",
                description="Search text recursively in files",
                input_schema={"path": "str", "query": "str"},
                output_schema={"matches": "list"},
                safety_level="low",
                timeout_seconds=10,
                tags=["search", "filesystem"],
            ),
            SearchTextTool(),
        )
