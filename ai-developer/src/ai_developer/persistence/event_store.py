from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from ai_developer.domain.models import Event


BASE_DIR = Path(__file__).resolve().parents[3]
DB_PATH = BASE_DIR / "data" / "ai_developer.db"


class EventStore:
    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or DB_PATH

    def append(self, event: Event) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO events (
                    id,
                    session_id,
                    run_id,
                    step_id,
                    event_type,
                    payload,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.id,
                    event.session_id,
                    event.run_id,
                    event.step_id,
                    event.event_type,
                    json.dumps(event.payload, ensure_ascii=False),
                    event.timestamp.isoformat(),
                ),
            )
            conn.commit()

    def list_all(self) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, session_id, run_id, step_id, event_type, payload, created_at
                FROM events
                ORDER BY created_at ASC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def list_by_run(self, run_id: str) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, session_id, run_id, step_id, event_type, payload, created_at
                FROM events
                WHERE run_id = ?
                ORDER BY created_at ASC
                """,
                (run_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def list_by_session(self, session_id: str) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, session_id, run_id, step_id, event_type, payload, created_at
                FROM events
                WHERE session_id = ?
                ORDER BY created_at ASC
                """,
                (session_id,),
            ).fetchall()
        return [dict(row) for row in rows]
