from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.application import RunQueryService, RunService
from app.schemas import CreateRunRequest, RunSummaryResponse

router = APIRouter(tags=["runs"])


@router.post("/runs", response_model=RunSummaryResponse)
def create_run(request: CreateRunRequest) -> RunSummaryResponse:
    service = RunService()
    return service.create_run(request)


@router.get("/runs", response_model=list[RunSummaryResponse])
def list_runs() -> list[RunSummaryResponse]:
    service = RunQueryService()
    return service.list_runs()


@router.get("/runs/{run_id}", response_model=RunSummaryResponse)
def get_run(run_id: str) -> RunSummaryResponse:
    service = RunQueryService()
    run = service.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
