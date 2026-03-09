from __future__ import annotations


def test_get_run_metrics_returns_basic_execution_data(client, tmp_workspace):
    create_payload = {
        "goal": "Crear README.md en el workspace y validarlo",
        "workspace_root": str(tmp_workspace),
    }
    create_response = client.post("/runs", json=create_payload)
    assert create_response.status_code in {200, 201}, create_response.text

    run_id = create_response.json()["run_id"]

    response = client.get(f"/metrics/runs/{run_id}")
    assert response.status_code == 200, response.text

    data = response.json()
    assert isinstance(data, dict)
    assert any(key in data for key in ["status", "run_status"])
    assert any(key in data for key in ["duration_ms", "duration"])
