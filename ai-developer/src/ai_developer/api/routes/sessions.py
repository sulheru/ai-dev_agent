from fastapi import APIRouter

from ai_developer.api.schemas import CreateSessionResponse
from ai_developer.common.ids import new_id
from ai_developer.domain.enums import SessionStatus
from ai_developer.domain.models import Session
from ai_developer.persistence.event_store import EventStore
from ai_developer.persistence.repositories import SessionRepository
from ai_developer.domain.models import Event


router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=CreateSessionResponse)
def create_session() -> CreateSessionResponse:
    session = Session(
        id=new_id("sess"),
        status=SessionStatus.ACTIVE,
    )

    SessionRepository().create(session)
    EventStore().append(
        Event(
            id=new_id("evt"),
            event_type="session_created",
            session_id=session.id,
            payload={"status": session.status.value},
        )
    )

    return CreateSessionResponse(
        session_id=session.id,
        status=session.status.value,
    )
