from __future__ import annotations


def test_get_system_metrics_returns_global_aggregates(client):
    response = client.get("/metrics/system")
    assert response.status_code == 200, response.text

    data = response.json()
    assert "runs_total" in data
    assert "runs_completed" in data
    assert "runs_failed" in data
