from __future__ import annotations

import shlex
from dataclasses import dataclass
from pathlib import Path


class ShellPolicyError(PermissionError):
    """Raised when a shell command violates tool safety policy."""


@dataclass(frozen=True)
class ShellPolicy:
    allowed_commands: tuple[str, ...] = (
        "pwd",
        "ls",
        "find",
        "cat",
        "head",
        "tail",
        "wc",
        "echo",
        "python",
        "python3",
        "git",
    )
    blocked_commands: tuple[str, ...] = (
        "rm",
        "mv",
        "sudo",
        "su",
        "chmod",
        "chown",
        "curl",
        "wget",
        "ssh",
        "scp",
        "rsync",
        "docker",
        "podman",
        "bash",
        "sh",
    )
    blocked_operator_tokens: tuple[str, ...] = (
        ";",
        "&&",
        "||",
        "|",
        ">",
        ">>",
        "<",
    )
    blocked_substrings: tuple[str, ...] = (
        "`",
        "$(",
    )
    max_timeout_seconds: int = 10
    max_output_chars: int = 4000


DEFAULT_SHELL_POLICY = ShellPolicy()


def parse_command(command: str) -> list[str]:
    command = (command or "").strip()
    if not command:
        raise ShellPolicyError("Command must not be empty")
    try:
        argv = shlex.split(command)
    except ValueError as exc:
        raise ShellPolicyError(f"Invalid command syntax: {exc}") from exc
    if not argv:
        raise ShellPolicyError("Command must not be empty")
    return argv


def resolve_workspace_cwd(workspace_root: str, cwd: str | None) -> Path:
    root = Path(workspace_root).resolve()

    if cwd is None or str(cwd).strip() == "":
        candidate = root
    else:
        raw = Path(cwd)
        candidate = raw.resolve() if raw.is_absolute() else (root / raw).resolve()

    if candidate != root and root not in candidate.parents:
        raise ShellPolicyError(
            f"cwd escapes workspace: cwd={candidate} workspace_root={root}"
        )
    return candidate


def validate_command(
    command: str,
    *,
    workspace_root: str,
    cwd: str | None,
    timeout_seconds: int,
    policy: ShellPolicy = DEFAULT_SHELL_POLICY,
) -> tuple[list[str], Path]:
    argv = parse_command(command)

    executable = Path(argv[0]).name

    if executable in policy.blocked_commands:
        raise ShellPolicyError(f"Command blocked by policy: {executable}")

    if executable not in policy.allowed_commands:
        raise ShellPolicyError(f"Command not allowed: {executable}")

    for token in argv:
        if token in policy.blocked_operator_tokens:
            raise ShellPolicyError(f"Blocked shell token detected: {token}")

        for blocked in policy.blocked_substrings:
            if blocked in token:
                raise ShellPolicyError(f"Blocked shell token detected: {blocked}")

    if timeout_seconds <= 0:
        raise ShellPolicyError("timeout_seconds must be greater than zero")

    if timeout_seconds > policy.max_timeout_seconds:
        raise ShellPolicyError(
            f"timeout_seconds exceeds policy max ({policy.max_timeout_seconds})"
        )

    resolved_cwd = resolve_workspace_cwd(workspace_root, cwd)
    return argv, resolved_cwd


def truncate_text(text: str, max_chars: int) -> tuple[str, bool]:
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars], True
