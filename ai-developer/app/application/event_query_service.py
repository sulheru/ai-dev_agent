from __future__ import annotations

from app.schemas.api_responses import EventResponse
from app.state.memory_store import store


class EventQueryService:
    def list_events(self, event_type: str | None = None) -> list[EventResponse]:
        records = store.list_events(event_type=event_type)
        return [EventResponse(**record) for record in records]

    def list_events_for_run(self, run_id: str) -> list[EventResponse]:
        records = store.list_events_for_run(run_id)
        return [EventResponse(**record) for record in records]
