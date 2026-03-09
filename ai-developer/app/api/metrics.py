from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.application import MetricsQueryService, RunQueryService
from app.schemas import MetricsRunResponse

router = APIRouter(tags=["metrics"])


@router.get("/metrics/runs", response_model=dict)
def get_global_metrics() -> dict:
    service = MetricsQueryService()
    return service.get_global_metrics()


@router.get("/metrics/runs/{run_id}", response_model=MetricsRunResponse)
def get_run_metrics(run_id: str) -> MetricsRunResponse:
    run_service = RunQueryService()
    run = run_service.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")

    metrics_service = MetricsQueryService()
    metrics = metrics_service.get_run_metrics(run_id)
    if metrics is None:
        raise HTTPException(status_code=404, detail="Metrics not found")

    return metrics
