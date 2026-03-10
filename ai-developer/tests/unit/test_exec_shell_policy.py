from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ai_developer.tools.builtin.exec_shell import run


def test_exec_shell_allows_pwd(tmp_path):
    result = run(str(tmp_path), {"command": "pwd"})
    assert result["status"] == "completed"
    assert result["returncode"] == 0
    assert str(tmp_path.resolve()) in result["stdout"]


def test_exec_shell_blocks_disallowed_command(tmp_path):
    try:
        run(str(tmp_path), {"command": "rm -rf /"})
    except PermissionError as exc:
        assert "blocked" in str(exc).lower() or "not allowed" in str(exc).lower()
    else:
        raise AssertionError("Expected PermissionError")


def test_exec_shell_blocks_shell_operator(tmp_path):
    try:
        run(str(tmp_path), {"command": "echo hola && whoami"})
    except PermissionError as exc:
        assert "blocked shell token" in str(exc).lower()
    else:
        raise AssertionError("Expected PermissionError")


def test_exec_shell_blocks_cwd_outside_workspace(tmp_path):
    outside = tmp_path.parent
    try:
        run(str(tmp_path), {"command": "pwd", "cwd": str(outside)})
    except PermissionError as exc:
        assert "escapes workspace" in str(exc).lower()
    else:
        raise AssertionError("Expected PermissionError")


def test_exec_shell_times_out(tmp_path):
    result = run(
        str(tmp_path),
        {
            "command": "python -c \"import time; time.sleep(2)\"",
            "timeout_seconds": 1,
        },
    )
    assert result["status"] == "timed_out"
    assert result["returncode"] is None


def test_exec_shell_truncates_stdout(tmp_path):
    result = run(
        str(tmp_path),
        {
            "command": "python -c \"print('x' * 10000)\"",
            "timeout_seconds": 2,
        },
    )
    assert result["status"] == "completed"
    assert result["stdout_truncated"] is True
    assert len(result["stdout"]) == 4000
