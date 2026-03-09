from pathlib import Path

from ai_developer.persistence.event_store import EventStore
from ai_developer.runtime.controller import RuntimeController


def main() -> None:
    workspace = Path("runs/vertical_slice_workspace").resolve()
    workspace.mkdir(parents=True, exist_ok=True)

    controller = RuntimeController()
    result = controller.execute_minimal_run(
        goal="Asegura que exista README.md en el workspace y resume el resultado.",
        workspace_root=str(workspace),
    )

    print("=== RUN RESULT ===")
    print(result)

    print("\n=== EVENTS FOR RUN ===")
    store = EventStore()
    for row in store.list_by_run(result["run_id"]):
        print(row)


if __name__ == "__main__":
    main()
