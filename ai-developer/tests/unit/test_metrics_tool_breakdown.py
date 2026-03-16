from __future__ import annotations

from datetime import UTC, datetime

from app.state.memory_store import InMemoryStore


def _event(
    *,
    event_type: str,
    tool_name: str,
    duration_ms: int | None = None,
) -> dict:
    return {
        "id": f"evt_{event_type}_{tool_name}_{duration_ms}",
        "event_type": event_type,
        "run_id": "run_1",
        "step_id": "step_1",
        "created_at": datetime.now(UTC),
        "payload": {
            "tool_name": tool_name,
            "duration_ms": duration_ms,
        },
        "source": "test",
    }


def test_run_metrics_include_tool_breakdown():
    store = InMemoryStore()

    store.save_run(
        {
            "run_id": "run_1",
            "session_id": "sess_1",
            "status": "completed",
            "started_at": datetime.now(UTC),
            "finished_at": datetime.now(UTC),
            "duration_ms": 120,
            "steps_total": 3,
            "tool_calls_total": 4,
        }
    )

    store.save_events(
        "run_1",
        [
            _event(event_type="tool_call_completed", tool_name="read_file", duration_ms=5),
            _event(event_type="tool_call_completed", tool_name="read_file", duration_ms=15),
            _event(event_type="tool_call_failed", tool_name="write_file", duration_ms=40),
            _event(event_type="tool_call_blocked", tool_name="delete_file", duration_ms=None),
        ],
    )

    metrics = store.get_run_metrics("run_1")
    assert metrics is not None

    breakdown = metrics["tools_breakdown"]

    assert breakdown["read_file"]["calls_total"] == 2
    assert breakdown["read_file"]["completed_total"] == 2
    assert breakdown["read_file"]["failed_total"] == 0
    assert breakdown["read_file"]["blocked_total"] == 0
    assert breakdown["read_file"]["timed_out_total"] == 0
    assert breakdown["read_file"]["avg_duration_ms"] == 10
    assert breakdown["read_file"]["max_duration_ms"] == 15
    assert breakdown["read_file"]["min_duration_ms"] == 5

    assert breakdown["write_file"]["calls_total"] == 1
    assert breakdown["write_file"]["completed_total"] == 0
    assert breakdown["write_file"]["failed_total"] == 1
    assert breakdown["write_file"]["blocked_total"] == 0
    assert breakdown["write_file"]["timed_out_total"] == 0
    assert breakdown["write_file"]["avg_duration_ms"] == 40
    assert breakdown["write_file"]["max_duration_ms"] == 40
    assert breakdown["write_file"]["min_duration_ms"] == 40

    assert breakdown["delete_file"]["calls_total"] == 1
    assert breakdown["delete_file"]["completed_total"] == 0
    assert breakdown["delete_file"]["failed_total"] == 0
    assert breakdown["delete_file"]["blocked_total"] == 1
    assert breakdown["delete_file"]["timed_out_total"] == 0
    assert breakdown["delete_file"]["avg_duration_ms"] == 0
    assert breakdown["delete_file"]["max_duration_ms"] == 0
    assert breakdown["delete_file"]["min_duration_ms"] == 0


def test_global_metrics_include_tool_breakdown():
    store = InMemoryStore()

    store.save_run(
        {
            "run_id": "run_1",
            "session_id": "sess_1",
            "status": "completed",
            "started_at": datetime.now(UTC),
            "finished_at": datetime.now(UTC),
            "duration_ms": 100,
            "steps_total": 2,
            "tool_calls_total": 2,
        }
    )
    store.save_run(
        {
            "run_id": "run_2",
            "session_id": "sess_1",
            "status": "failed",
            "started_at": datetime.now(UTC),
            "finished_at": datetime.now(UTC),
            "duration_ms": 200,
            "steps_total": 2,
            "tool_calls_total": 2,
        }
    )

    store.save_events(
        "run_1",
        [
            {
                "id": "evt_1",
                "event_type": "tool_call_completed",
                "run_id": "run_1",
                "step_id": "step_1",
                "created_at": datetime.now(UTC),
                "payload": {"tool_name": "read_file", "duration_ms": 10},
                "source": "test",
            },
            {
                "id": "evt_2",
                "event_type": "tool_call_timeout",
                "run_id": "run_1",
                "step_id": "step_2",
                "created_at": datetime.now(UTC),
                "payload": {"tool_name": "search_text", "duration_ms": 50},
                "source": "test",
            },
        ],
    )

    store.save_events(
        "run_2",
        [
            {
                "id": "evt_3",
                "event_type": "tool_call_completed",
                "run_id": "run_2",
                "step_id": "step_1",
                "created_at": datetime.now(UTC),
                "payload": {"tool_name": "read_file", "duration_ms": 20},
                "source": "test",
            },
            {
                "id": "evt_4",
                "event_type": "tool_call_failed",
                "run_id": "run_2",
                "step_id": "step_2",
                "created_at": datetime.now(UTC),
                "payload": {"tool_name": "write_file", "duration_ms": 70},
                "source": "test",
            },
        ],
    )

    metrics = store.get_global_metrics()
    breakdown = metrics["tools_breakdown"]

    assert breakdown["read_file"]["calls_total"] == 2
    assert breakdown["read_file"]["completed_total"] == 2
    assert breakdown["read_file"]["avg_duration_ms"] == 15
    assert breakdown["read_file"]["max_duration_ms"] == 20
    assert breakdown["read_file"]["min_duration_ms"] == 10

    assert breakdown["search_text"]["calls_total"] == 1
    assert breakdown["search_text"]["timed_out_total"] == 1
    assert breakdown["search_text"]["avg_duration_ms"] == 50

    assert breakdown["write_file"]["calls_total"] == 1
    assert breakdown["write_file"]["failed_total"] == 1
    assert breakdown["write_file"]["avg_duration_ms"] == 70
