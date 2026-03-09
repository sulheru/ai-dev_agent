from ai_developer.domain.enums import ToolSafetyLevel
from ai_developer.domain.models import ToolDefinition


def get_tool_definitions() -> dict[str, ToolDefinition]:
    tools = [
        ToolDefinition(
            tool_name="list_directory",
            category="filesystem",
            description="Lista el contenido de un directorio dentro del workspace.",
            safety_level=ToolSafetyLevel.LOW,
        ),
        ToolDefinition(
            tool_name="write_file",
            category="filesystem",
            description="Escribe contenido en un archivo dentro del workspace.",
            safety_level=ToolSafetyLevel.MEDIUM,
        ),
        ToolDefinition(
            tool_name="read_file",
            category="filesystem",
            description="Lee el contenido de un archivo dentro del workspace.",
            safety_level=ToolSafetyLevel.LOW,
        ),
        ToolDefinition(
            tool_name="search_text",
            category="filesystem",
            description="Busca texto en archivos dentro del workspace.",
            safety_level=ToolSafetyLevel.LOW,
        ),
        ToolDefinition(
            tool_name="exec_shell",
            category="shell",
            description="Ejecuta un comando shell permitido dentro del workspace.",
            safety_level=ToolSafetyLevel.HIGH,
        ),
    ]
    return {tool.tool_name: tool for tool in tools}
