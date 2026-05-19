from fastapi import FastAPI

from app.api.v1.routes import router
from app.core.config import settings


app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(router)


@app.get("/health")
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "app": settings.app_name,
        "index_dir": str(settings.index_dir),
    }
