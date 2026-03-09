from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.application import MetricsQueryService, RunQueryService

router = APIRouter(tags=["metrics"])


@router.get("/metrics/system", response_model=dict)
@router.get("/metrics/runs", response_model=dict)
def get_global_metrics() -> dict:
    service = MetricsQueryService()
    return service.get_global_metrics()


@router.get("/metrics/runs/{run_id}", response_model=dict)
def get_run_metrics(run_id: str) -> dict:
    run_service = RunQueryService()
    run = run_service.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")

    metrics_service = MetricsQueryService()
    metrics = metrics_service.get_run_metrics(run_id)
    if metrics is None:
        raise HTTPException(status_code=404, detail="Metrics not found")

    if hasattr(metrics, "model_dump"):
        metrics_payload = metrics.model_dump()
    elif hasattr(metrics, "dict"):
        metrics_payload = metrics.dict()
    elif isinstance(metrics, dict):
        metrics_payload = dict(metrics)
    else:
        metrics_payload = {"metrics": metrics}

    run_status = None
    if isinstance(run, dict):
        run_status = run.get("status")
    elif hasattr(run, "status"):
        run_status = run.status

    return {
        "run_id": run_id,
        "run_status": run_status,
        **metrics_payload,
    }
