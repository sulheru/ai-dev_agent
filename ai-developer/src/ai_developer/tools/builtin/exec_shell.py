from __future__ import annotations

import subprocess

from ai_developer.tools.shell_safety import (
    DEFAULT_SHELL_POLICY,
    ShellPolicyError,
    truncate_text,
    validate_command,
)


def run(workspace_root: str, input_payload: dict) -> dict:
    command = input_payload["command"]
    cwd = input_payload.get("cwd")
    timeout_seconds = int(
        input_payload.get("timeout_seconds", DEFAULT_SHELL_POLICY.max_timeout_seconds)
    )

    argv, resolved_cwd = validate_command(
        command,
        workspace_root=workspace_root,
        cwd=cwd,
        timeout_seconds=timeout_seconds,
        policy=DEFAULT_SHELL_POLICY,
    )

    try:
        completed = subprocess.run(
            argv,
            shell=False,
            cwd=str(resolved_cwd),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        stdout, stdout_truncated = truncate_text(
            completed.stdout, DEFAULT_SHELL_POLICY.max_output_chars
        )
        stderr, stderr_truncated = truncate_text(
            completed.stderr, DEFAULT_SHELL_POLICY.max_output_chars
        )

        return {
            "status": "completed" if completed.returncode == 0 else "failed",
            "command": command,
            "argv": argv,
            "cwd": str(resolved_cwd),
            "returncode": completed.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "stdout_truncated": stdout_truncated,
            "stderr_truncated": stderr_truncated,
            "blocked": False,
        }

    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        stdout, stdout_truncated = truncate_text(
            stdout, DEFAULT_SHELL_POLICY.max_output_chars
        )
        stderr, stderr_truncated = truncate_text(
            stderr, DEFAULT_SHELL_POLICY.max_output_chars
        )

        return {
            "status": "timed_out",
            "command": command,
            "argv": argv,
            "cwd": str(resolved_cwd),
            "returncode": None,
            "stdout": stdout,
            "stderr": stderr or f"Command timed out after {timeout_seconds}s",
            "stdout_truncated": stdout_truncated,
            "stderr_truncated": stderr_truncated,
            "blocked": False,
        }

    except ShellPolicyError:
        raise
