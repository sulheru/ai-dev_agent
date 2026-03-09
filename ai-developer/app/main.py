from __future__ import annotations

from fastapi import FastAPI

from app.api import events_router, metrics_router, runs_router, sessions_router

app = FastAPI(
    title="AI-Developer",
    version="0.2.0",
    description="AI-Developer V2 runtime API",
)

app.include_router(sessions_router)
app.include_router(runs_router)
app.include_router(events_router)
app.include_router(metrics_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
