from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.application import EventQueryService, RunQueryService
from app.schemas import EventResponse

router = APIRouter(tags=["events"])


@router.get("/events", response_model=list[EventResponse])
def list_events(event_type: str | None = Query(default=None)) -> list[EventResponse]:
    service = EventQueryService()
    return service.list_events(event_type=event_type)


@router.get("/runs/{run_id}/events", response_model=list[EventResponse])
def list_run_events(run_id: str) -> list[EventResponse]:
    run_service = RunQueryService()
    run = run_service.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")

    event_service = EventQueryService()
    return event_service.list_events_for_run(run_id)
