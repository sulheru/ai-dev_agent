from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ai_developer.tools.shell_safety import (
    ShellPolicyError,
    resolve_workspace_cwd,
    validate_command,
)


def test_resolve_workspace_cwd_accepts_root(tmp_path):
    resolved = resolve_workspace_cwd(str(tmp_path), None)
    assert resolved == tmp_path.resolve()


def test_resolve_workspace_cwd_accepts_relative_inside_workspace(tmp_path):
    subdir = tmp_path / "subdir"
    subdir.mkdir()
    resolved = resolve_workspace_cwd(str(tmp_path), "subdir")
    assert resolved == subdir.resolve()


def test_resolve_workspace_cwd_rejects_outside_workspace(tmp_path):
    try:
        resolve_workspace_cwd(str(tmp_path), str(tmp_path.parent))
    except ShellPolicyError as exc:
        assert "escapes workspace" in str(exc).lower()
    else:
        raise AssertionError("Expected ShellPolicyError")


def test_validate_command_rejects_unknown_command(tmp_path):
    try:
        validate_command(
            "unknowncmd arg1",
            workspace_root=str(tmp_path),
            cwd=None,
            timeout_seconds=1,
        )
    except ShellPolicyError as exc:
        assert "not allowed" in str(exc).lower()
    else:
        raise AssertionError("Expected ShellPolicyError")


def test_validate_command_rejects_shell_tokens(tmp_path):
    try:
        validate_command(
            "echo hola && whoami",
            workspace_root=str(tmp_path),
            cwd=None,
            timeout_seconds=1,
        )
    except ShellPolicyError as exc:
        assert "blocked shell token" in str(exc).lower()
    else:
        raise AssertionError("Expected ShellPolicyError")
