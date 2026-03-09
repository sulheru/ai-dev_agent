from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


class InMemoryStore:
    """
    Store temporal en memoria para la V2 temprana.

    Mantiene:
    - sesiones
    - runs
    - eventos
    - métricas derivadas básicas

    Más adelante esto se sustituirá o respaldará con SQLite/read models.
    """

    def __init__(self) -> None:
        self.sessions: dict[str, dict[str, Any]] = {}
        self.runs: dict[str, dict[str, Any]] = {}
        self.events_by_run: dict[str, list[dict[str, Any]]] = {}

    def create_session(self, session_id: str, initial_message: str | None = None) -> dict[str, Any]:
        record = {
            "session_id": session_id,
            "status": "created",
            "created_at": datetime.now(UTC),
            "initial_message": initial_message,
        }
        self.sessions[session_id] = record
        return record

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        return self.sessions.get(session_id)

    def list_runs_for_session(self, session_id: str) -> list[dict[str, Any]]:
        items = [run for run in self.runs.values() if run["session_id"] == session_id]
        return sorted(items, key=lambda item: item["started_at"] or item["finished_at"] or datetime.now(UTC))

    def save_run(self, run_record: dict[str, Any]) -> None:
        self.runs[run_record["run_id"]] = run_record

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        return self.runs.get(run_id)

    def list_runs(self) -> list[dict[str, Any]]:
        return sorted(
            self.runs.values(),
            key=lambda item: item["started_at"] or item["finished_at"] or datetime.now(UTC),
        )

    def save_events(self, run_id: str, events: list[dict[str, Any]]) -> None:
        self.events_by_run[run_id] = list(events)

    def list_events_for_run(self, run_id: str) -> list[dict[str, Any]]:
        return list(self.events_by_run.get(run_id, []))

    def list_events(self, event_type: str | None = None) -> list[dict[str, Any]]:
        all_events: list[dict[str, Any]] = []
        for events in self.events_by_run.values():
            all_events.extend(events)

        if event_type:
            all_events = [event for event in all_events if event["event_type"] == event_type]

        return sorted(all_events, key=lambda item: item["created_at"])

    def get_run_metrics(self, run_id: str) -> dict[str, Any] | None:
        run = self.get_run(run_id)
        if run is None:
            return None

        events = self.list_events_for_run(run_id)
        replans_total = sum(1 for event in events if event["event_type"] == "replanning_completed")
        errors_total = sum(
            1
            for event in events
            if event["event_type"] in {"tool_call_failed", "tool_call_timeout", "run_failed"}
        )

        return {
            "run_id": run_id,
            "duration_ms": run.get("duration_ms"),
            "steps_total": run.get("steps_total", 0),
            "tool_calls_total": run.get("tool_calls_total", 0),
            "replans_total": replans_total,
            "errors_total": errors_total,
            "final_status": run.get("status", "unknown"),
        }

    def get_global_metrics(self) -> dict[str, Any]:
        runs = self.list_runs()
        total_runs = len(runs)
        completed_runs = sum(1 for run in runs if run["status"] == "completed")
        failed_runs = sum(1 for run in runs if run["status"] == "failed")
        avg_duration = None

        durations = [run["duration_ms"] for run in runs if run.get("duration_ms") is not None]
        if durations:
            avg_duration = int(sum(durations) / len(durations))

        return {
            "runs_total": total_runs,
            "runs_completed": completed_runs,
            "runs_failed": failed_runs,
            "average_duration_ms": avg_duration,
        }


store = InMemoryStore()
