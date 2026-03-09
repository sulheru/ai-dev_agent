from __future__ import annotations


def test_post_runs_creates_a_run(client, tmp_workspace):
    payload = {
        "goal": "Crear README.md en el workspace y validarlo",
        "workspace_root": str(tmp_workspace),
    }

    response = client.post("/runs", json=payload)

    assert response.status_code in {200, 201}, response.text
    data = response.json()

    assert "run_id" in data
    assert data["run_id"]
