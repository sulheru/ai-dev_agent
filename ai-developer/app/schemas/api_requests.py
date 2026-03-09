from __future__ import annotations

from pydantic import BaseModel


class CreateSessionRequest(BaseModel):
    initial_message: str | None = None


class CreateRunRequest(BaseModel):
    session_id: str | None = None
    goal: str
    workspace_root: str | None = None
