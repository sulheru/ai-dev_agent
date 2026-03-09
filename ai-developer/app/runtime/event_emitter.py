from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from app.schemas import EventEnvelope


class EventEmitter:
    """
    Generador simple de eventos estructurados.
    En esta fase no persiste; solo crea envelopes homogéneos.
    """

    def emit(
        self,
        *,
        event_type: str,
        session_id: str,
        run_id: str | None,
        payload: dict,
        step_id: str | None = None,
        source: str = "runtime",
    ) -> EventEnvelope:
        return EventEnvelope(
            id=f"evt_{uuid4().hex[:16]}",
            session_id=session_id,
            run_id=run_id,
            step_id=step_id,
            event_type=event_type,
            payload=payload,
            created_at=datetime.now(UTC),
            source=source,
        )
