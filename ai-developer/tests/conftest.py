from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from tests._imports import ensure_project_paths, import_first


@pytest.fixture
def project_root() -> Path:
    return ensure_project_paths()


@pytest.fixture
def fixtures_dir(project_root: Path) -> Path:
    return project_root / "tests" / "fixtures"


@pytest.fixture
def tmp_workspace(tmp_path: Path) -> Path:
    ws = tmp_path / "workspace"
    ws.mkdir(parents=True, exist_ok=True)
    return ws


@pytest.fixture
def empty_workspace(fixtures_dir: Path, tmp_path: Path) -> Path:
    src = fixtures_dir / "workspaces" / "empty_workspace"
    dst = tmp_path / "empty_workspace"
    shutil.copytree(src, dst, dirs_exist_ok=True)
    return dst


@pytest.fixture
def simple_project_workspace(fixtures_dir: Path, tmp_path: Path) -> Path:
    src = fixtures_dir / "workspaces" / "simple_project"
    dst = tmp_path / "simple_project"
    shutil.copytree(src, dst, dirs_exist_ok=True)
    return dst


@pytest.fixture
def isolated_db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_ai_developer.db"


@pytest.fixture
def test_env(monkeypatch: pytest.MonkeyPatch, isolated_db_path: Path, tmp_path: Path) -> dict[str, str]:
    env = {
        "AI_DEVELOPER_DB_PATH": str(isolated_db_path),
        "AI_DEVELOPER_RUNS_ROOT": str(tmp_path / "runs"),
        "AI_DEVELOPER_ENV": "test",
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return env


@pytest.fixture
def app(project_root: Path, test_env):
    return import_first(
        [
            ("app.main", "app"),
            ("src.ai_developer.api.main", "app"),
            ("main", "app"),
        ]
    )


@pytest.fixture
def client(app):
    from fastapi.testclient import TestClient
    return TestClient(app)
