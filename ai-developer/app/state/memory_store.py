from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


TERMINAL_TOOL_EVENT_TO_STATUS_FIELD = {
    "tool_call_completed": "completed_total",
    "tool_call_failed": "failed_total",
    "tool_call_blocked": "blocked_total",
    "tool_call_timeout": "timed_out_total",
}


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

        replans_total = sum(
            1 for event in events if event["event_type"] == "replanning_completed"
        )

        tools_completed = sum(
            1 for event in events if event["event_type"] == "tool_call_completed"
        )
        tools_failed = sum(
            1 for event in events if event["event_type"] == "tool_call_failed"
        )
        tools_blocked = sum(
            1 for event in events if event["event_type"] == "tool_call_blocked"
        )
        tools_timed_out = sum(
            1 for event in events if event["event_type"] == "tool_call_timeout"
        )

        tool_durations = self._collect_tool_durations(events)
        tool_avg_duration_ms = int(sum(tool_durations) / len(tool_durations)) if tool_durations else 0
        tool_max_duration_ms = max(tool_durations) if tool_durations else 0
        tool_min_duration_ms = min(tool_durations) if tool_durations else 0

        tools_breakdown = self._collect_tool_breakdown(events)

        errors_total = tools_failed + tools_blocked + tools_timed_out

        return {
            "run_id": run_id,
            "duration_ms": run.get("duration_ms"),
            "steps_total": run.get("steps_total", 0),
            "tool_calls_total": run.get("tool_calls_total", 0),
            "tools_completed": tools_completed,
            "tools_failed": tools_failed,
            "tools_blocked": tools_blocked,
            "tools_timed_out": tools_timed_out,
            "tool_avg_duration_ms": tool_avg_duration_ms,
            "tool_max_duration_ms": tool_max_duration_ms,
            "tool_min_duration_ms": tool_min_duration_ms,
            "tools_breakdown": tools_breakdown,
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

        tool_calls_total = 0
        tools_completed = 0
        tools_failed = 0
        tools_blocked = 0
        tools_timed_out = 0
        errors_total = 0
        replans_total = 0

        all_events = self.list_events()
        all_tool_durations = self._collect_tool_durations(all_events)
        tools_breakdown = self._collect_tool_breakdown(all_events)

        for run in runs:
            run_metrics = self.get_run_metrics(run["run_id"])
            if run_metrics is None:
                continue

            tool_calls_total += run_metrics.get("tool_calls_total", 0)
            tools_completed += run_metrics.get("tools_completed", 0)
            tools_failed += run_metrics.get("tools_failed", 0)
            tools_blocked += run_metrics.get("tools_blocked", 0)
            tools_timed_out += run_metrics.get("tools_timed_out", 0)
            errors_total += run_metrics.get("errors_total", 0)
            replans_total += run_metrics.get("replans_total", 0)

        tool_avg_duration_ms = int(sum(all_tool_durations) / len(all_tool_durations)) if all_tool_durations else 0
        tool_max_duration_ms = max(all_tool_durations) if all_tool_durations else 0
        tool_min_duration_ms = min(all_tool_durations) if all_tool_durations else 0

        return {
            "runs_total": total_runs,
            "runs_completed": completed_runs,
            "runs_failed": failed_runs,
            "average_duration_ms": avg_duration,
            "tool_calls_total": tool_calls_total,
            "tools_completed": tools_completed,
            "tools_failed": tools_failed,
            "tools_blocked": tools_blocked,
            "tools_timed_out": tools_timed_out,
            "tool_avg_duration_ms": tool_avg_duration_ms,
            "tool_max_duration_ms": tool_max_duration_ms,
            "tool_min_duration_ms": tool_min_duration_ms,
            "tools_breakdown": tools_breakdown,
            "errors_total": errors_total,
            "replans_total": replans_total,
        }

    def _collect_tool_durations(self, events: list[dict[str, Any]]) -> list[int]:
        terminal_event_types = set(TERMINAL_TOOL_EVENT_TO_STATUS_FIELD.keys())

        durations: list[int] = []

        for event in events:
            if event.get("event_type") not in terminal_event_types:
                continue

            payload = event.get("payload") or {}
            duration_ms = payload.get("duration_ms")

            if isinstance(duration_ms, int) and duration_ms >= 0:
                durations.append(duration_ms)

        return durations

    def _collect_tool_breakdown(self, events: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
        breakdown: dict[str, dict[str, int]] = {}

        for event in events:
            event_type = event.get("event_type")
            metric_field = TERMINAL_TOOL_EVENT_TO_STATUS_FIELD.get(event_type)
            if metric_field is None:
                continue

            payload = event.get("payload") or {}
            tool_name = payload.get("tool_name")
            if not isinstance(tool_name, str) or not tool_name:
                continue

            bucket = breakdown.setdefault(
                tool_name,
                {
                    "calls_total": 0,
                    "completed_total": 0,
                    "failed_total": 0,
                    "blocked_total": 0,
                    "timed_out_total": 0,
                    "avg_duration_ms": 0,
                    "max_duration_ms": 0,
                    "min_duration_ms": 0,
                    "_duration_sum_ms": 0,
                    "_duration_count": 0,
                },
            )

            bucket["calls_total"] += 1
            bucket[metric_field] += 1

            duration_ms = payload.get("duration_ms")
            if isinstance(duration_ms, int) and duration_ms >= 0:
                bucket["_duration_sum_ms"] += duration_ms
                bucket["_duration_count"] += 1

                if bucket["_duration_count"] == 1:
                    bucket["max_duration_ms"] = duration_ms
                    bucket["min_duration_ms"] = duration_ms
                else:
                    bucket["max_duration_ms"] = max(bucket["max_duration_ms"], duration_ms)
                    bucket["min_duration_ms"] = min(bucket["min_duration_ms"], duration_ms)

        for bucket in breakdown.values():
            duration_count = bucket.pop("_duration_count")
            duration_sum = bucket.pop("_duration_sum_ms")
            bucket["avg_duration_ms"] = int(duration_sum / duration_count) if duration_count else 0

        return breakdown


store = InMemoryStore()
