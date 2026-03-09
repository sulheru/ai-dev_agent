from pydantic import BaseModel


class CreateSessionResponse(BaseModel):
    session_id: str
    status: str


class CreateRunRequest(BaseModel):
    goal: str
    workspace_root: str


class CreateRunResponse(BaseModel):
    session_id: str
    run_id: str
    status: str
    summary: str


class RunResponse(BaseModel):
    id: str
    session_id: str
    goal: str
    status: str
    workspace_root: str
    summary: str | None = None
    created_at: str
    started_at: str | None = None
    completed_at: str | None = None
    updated_at: str
