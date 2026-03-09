from fastapi import APIRouter, HTTPException

from ai_developer.api.schemas import CreateRunRequest, CreateRunResponse, RunResponse
from ai_developer.persistence.event_store import EventStore
from ai_developer.persistence.repositories import RunRepository
from ai_developer.runtime.controller import RuntimeController


router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=CreateRunResponse)
def create_and_execute_run(payload: CreateRunRequest) -> CreateRunResponse:
    result = RuntimeController().execute_minimal_run(
        goal=payload.goal,
        workspace_root=payload.workspace_root,
    )

    return CreateRunResponse(
        session_id=result["session_id"],
        run_id=result["run_id"],
        status=result["status"],
        summary=result["summary"],
    )


@router.get("/{run_id}", response_model=RunResponse)
def get_run(run_id: str) -> RunResponse:
    row = RunRepository().get(run_id)
    if not row:
        raise HTTPException(status_code=404, detail="Run not found")

    return RunResponse(**row)


@router.get("/{run_id}/events")
def get_run_events(run_id: str) -> list[dict]:
    return EventStore().list_by_run(run_id)
