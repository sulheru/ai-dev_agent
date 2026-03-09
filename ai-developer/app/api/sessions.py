from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.application import RunService, SessionQueryService
from app.schemas import CreateSessionRequest, RunSummaryResponse, SessionResponse

router = APIRouter(tags=["sessions"])


@router.post("/sessions", response_model=SessionResponse)
def create_session(request: CreateSessionRequest) -> SessionResponse:
    service = RunService()
    return service.create_session(initial_message=request.initial_message)


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: str) -> SessionResponse:
    service = SessionQueryService()
    session = service.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/sessions/{session_id}/runs", response_model=list[RunSummaryResponse])
def get_session_runs(session_id: str) -> list[RunSummaryResponse]:
    session_service = SessionQueryService()
    session = session_service.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    return session_service.get_session_runs(session_id)
