from __future__ import annotations

from app.schemas.api_responses import RunSummaryResponse, SessionResponse
from app.state.memory_store import store


class SessionQueryService:
    def get_session(self, session_id: str) -> SessionResponse | None:
        record = store.get_session(session_id)
        if record is None:
            return None

        return SessionResponse(
            session_id=record["session_id"],
            status=record["status"],
            created_at=record["created_at"],
        )

    def get_session_runs(self, session_id: str) -> list[RunSummaryResponse]:
        records = store.list_runs_for_session(session_id)
        return [RunSummaryResponse(**record) for record in records]
