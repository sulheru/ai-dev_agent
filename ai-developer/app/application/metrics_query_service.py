from __future__ import annotations

from app.schemas.api_responses import MetricsRunResponse, MetricsSystemResponse
from app.state.memory_store import store


class MetricsQueryService:
    def get_run_metrics(self, run_id: str) -> MetricsRunResponse | None:
        metrics = store.get_run_metrics(run_id)
        if metrics is None:
            return None
        return MetricsRunResponse(**metrics)

    def get_global_metrics(self) -> MetricsSystemResponse:
        metrics = store.get_global_metrics()
        return MetricsSystemResponse(**metrics)
