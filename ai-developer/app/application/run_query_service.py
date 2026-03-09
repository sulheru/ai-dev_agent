from __future__ import annotations

from app.schemas.api_responses import RunSummaryResponse
from app.state.memory_store import store


class RunQueryService:
    def get_run(self, run_id: str) -> RunSummaryResponse | None:
        record = store.get_run(run_id)
        if record is None:
            return None
        return RunSummaryResponse(**record)

    def list_runs(self) -> list[RunSummaryResponse]:
        return [RunSummaryResponse(**record) for record in store.list_runs()]
