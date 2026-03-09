from ai_developer.common.ids import new_id
from ai_developer.domain.models import Event
from ai_developer.persistence.event_store import EventStore


def main() -> None:
    store = EventStore()

    session_id = new_id("sess")
    run_id = new_id("run")
    step_id = new_id("step")

    events = [
        Event(
            id=new_id("evt"),
            event_type="session_created",
            session_id=session_id,
            payload={"status": "created"},
            source="test_script",
        ),
        Event(
            id=new_id("evt"),
            event_type="run_created",
            session_id=session_id,
            run_id=run_id,
            payload={"goal": "crear vertical slice mínimo"},
            source="test_script",
        ),
        Event(
            id=new_id("evt"),
            event_type="step_started",
            session_id=session_id,
            run_id=run_id,
            step_id=step_id,
            payload={"title": "listar directorio raíz"},
            source="test_script",
        ),
    ]

    for event in events:
        store.append(event)

    print("Events stored successfully.")
    print("")
    print("All events:")
    for row in store.list_all():
        print(row)


if __name__ == "__main__":
    main()
