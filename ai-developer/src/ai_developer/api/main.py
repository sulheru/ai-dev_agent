from fastapi import FastAPI

from ai_developer.api.routes.runs import router as runs_router
from ai_developer.api.routes.sessions import router as sessions_router


app = FastAPI(title="AI Developer Agent", version="0.1.0")

app.include_router(sessions_router)
app.include_router(runs_router)


@app.get("/")
def root() -> dict:
    return {
        "name": "AI Developer Agent",
        "version": "0.1.0",
        "status": "ok",
    }
