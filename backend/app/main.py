from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.services.state_store import init_state_store

settings = get_settings()
app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def startup() -> None:
    init_state_store()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_prefix)

