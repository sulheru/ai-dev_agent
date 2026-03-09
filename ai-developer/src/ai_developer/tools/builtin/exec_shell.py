import subprocess
from pathlib import Path


def run(workspace_root: str, input_payload: dict) -> dict:
    command = input_payload["command"]

    allowed_prefixes = (
        "pwd",
        "ls",
        "find",
        "cat",
        "head",
        "tail",
        "wc",
        "echo",
        "python --version",
        "python3 --version",
        "git status",
    )

    if not any(command == prefix or command.startswith(prefix + " ") for prefix in allowed_prefixes):
        raise PermissionError(f"Command not allowed: {command}")

    root = Path(workspace_root).resolve()

    completed = subprocess.run(
        command,
        shell=True,
        cwd=str(root),
        capture_output=True,
        text=True,
        timeout=10,
    )

    return {
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }
