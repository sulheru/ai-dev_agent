from __future__ import annotations


def test_get_run_events_returns_structured_timeline(client, tmp_workspace):
    create_payload = {
        "goal": "Crear README.md en el workspace y validarlo",
        "workspace_root": str(tmp_workspace),
    }
    create_response = client.post("/runs", json=create_payload)
    assert create_response.status_code in {200, 201}, create_response.text

    run_id = create_response.json()["run_id"]

    response = client.get(f"/runs/{run_id}/events")
    assert response.status_code == 200, response.text

    data = response.json()
    events = data if isinstance(data, list) else data.get("events", [])
    assert isinstance(events, list)
    assert len(events) > 0

    event_types = []
    for evt in events:
        if isinstance(evt, dict):
            event_types.append(evt.get("event_type") or evt.get("type"))

    assert any(e in event_types for e in ["run_created", "run_started"])
    assert any(e in event_types for e in ["run_completed", "validation_success"])
