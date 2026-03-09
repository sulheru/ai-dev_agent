from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from ai_developer.domain.models import (
    ConversationMessage,
    Observation,
    Plan,
    Run,
    Session,
    Step,
    ToolCall,
)


BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "data" / "ai_developer.db"


def _conn(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


class SessionRepository:
    def create(self, session: Session) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO sessions (id, status, created_at, updated_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    session.id,
                    session.status.value,
                    session.created_at.isoformat(),
                    session.updated_at.isoformat(),
                ),
            )
            conn.commit()

    def get(self, session_id: str) -> dict | None:
        with _conn() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?",
                (session_id,),
            ).fetchone()
        return dict(row) if row else None


class MessageRepository:
    def create(self, message: ConversationMessage) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO conversation_messages (
                    id, session_id, role, content, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    message.id,
                    message.session_id,
                    message.role.value,
                    message.content,
                    message.created_at.isoformat(),
                ),
            )
            conn.commit()


class RunRepository:
    def create(self, run: Run) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO runs (
                    id, session_id, goal, status, workspace_root,
                    summary, created_at, started_at, completed_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.id,
                    run.session_id,
                    run.goal,
                    run.status.value,
                    run.workspace_root,
                    run.summary,
                    run.created_at.isoformat(),
                    run.started_at.isoformat() if run.started_at else None,
                    run.completed_at.isoformat() if run.completed_at else None,
                    run.updated_at.isoformat(),
                ),
            )
            conn.commit()

    def update_status(
        self,
        run_id: str,
        status: str,
        started_at: str | None = None,
        completed_at: str | None = None,
        summary: str | None = None,
        current_step_id: str | None = None,
        updated_at: str | None = None,
    ) -> None:
        with _conn() as conn:
            conn.execute(
                """
                UPDATE runs
                SET status = ?,
                    started_at = COALESCE(?, started_at),
                    completed_at = COALESCE(?, completed_at),
                    summary = COALESCE(?, summary),
                    updated_at = COALESCE(?, updated_at)
                WHERE id = ?
                """,
                (
                    status,
                    started_at,
                    completed_at,
                    summary,
                    updated_at,
                    run_id,
                ),
            )
            conn.commit()

    def get(self, run_id: str) -> dict | None:
        with _conn() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM runs WHERE id = ?",
                (run_id,),
            ).fetchone()
        return dict(row) if row else None


class PlanRepository:
    def create(self, plan: Plan) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO plans (id, run_id, version, plan_text, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    plan.id,
                    plan.run_id,
                    plan.version,
                    plan.plan_text,
                    plan.created_at.isoformat(),
                ),
            )
            conn.commit()


class StepRepository:
    def create(self, step: Step) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO steps (
                    id, run_id, plan_id, step_index, title, status,
                    tool_name, input_payload, output_payload, error_text,
                    created_at, started_at, completed_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    step.id,
                    step.run_id,
                    step.plan_id,
                    step.step_index,
                    step.title,
                    step.status.value,
                    step.tool_name,
                    json.dumps(step.input_payload, ensure_ascii=False),
                    json.dumps(step.output_payload, ensure_ascii=False),
                    step.error_info,
                    step.created_at.isoformat(),
                    step.started_at.isoformat() if step.started_at else None,
                    step.completed_at.isoformat() if step.completed_at else None,
                    step.updated_at.isoformat(),
                ),
            )
            conn.commit()

    def update(
        self,
        step_id: str,
        status: str,
        output_payload: dict | None = None,
        error_text: str | None = None,
        started_at: str | None = None,
        completed_at: str | None = None,
        updated_at: str | None = None,
    ) -> None:
        with _conn() as conn:
            conn.execute(
                """
                UPDATE steps
                SET status = ?,
                    output_payload = COALESCE(?, output_payload),
                    error_text = COALESCE(?, error_text),
                    started_at = COALESCE(?, started_at),
                    completed_at = COALESCE(?, completed_at),
                    updated_at = COALESCE(?, updated_at)
                WHERE id = ?
                """,
                (
                    status,
                    json.dumps(output_payload, ensure_ascii=False) if output_payload is not None else None,
                    error_text,
                    started_at,
                    completed_at,
                    updated_at,
                    step_id,
                ),
            )
            conn.commit()


class ToolCallRepository:
    def create(self, tool_call: ToolCall) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO tool_calls (
                    id, run_id, step_id, tool_name, status,
                    input_payload, output_payload, error_text,
                    started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tool_call.id,
                    tool_call.run_id,
                    tool_call.step_id,
                    tool_call.tool_name,
                    tool_call.status.value,
                    json.dumps(tool_call.input_payload, ensure_ascii=False),
                    json.dumps(tool_call.output_payload, ensure_ascii=False),
                    tool_call.error_info,
                    tool_call.started_at.isoformat(),
                    tool_call.finished_at.isoformat() if tool_call.finished_at else None,
                ),
            )
            conn.commit()

    def update(
        self,
        tool_call_id: str,
        status: str,
        output_payload: dict | None = None,
        error_text: str | None = None,
        completed_at: str | None = None,
    ) -> None:
        with _conn() as conn:
            conn.execute(
                """
                UPDATE tool_calls
                SET status = ?,
                    output_payload = COALESCE(?, output_payload),
                    error_text = COALESCE(?, error_text),
                    completed_at = COALESCE(?, completed_at)
                WHERE id = ?
                """,
                (
                    status,
                    json.dumps(output_payload, ensure_ascii=False) if output_payload is not None else None,
                    error_text,
                    completed_at,
                    tool_call_id,
                ),
            )
            conn.commit()


class ObservationRepository:
    def create(self, observation: Observation) -> None:
        with _conn() as conn:
            conn.execute(
                """
                INSERT INTO observations (
                    id, run_id, step_id, observation_type, content, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    observation.id,
                    observation.run_id,
                    observation.step_id,
                    observation.observation_type.value,
                    observation.content,
                    observation.created_at.isoformat(),
                ),
            )
            conn.commit()
