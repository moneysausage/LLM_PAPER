from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routes import review, upload
from app.storage.repository import ReviewRepository

app = FastAPI(title="LLM 论文格式审查系统", version="0.1.0")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(upload.router)
app.include_router(review.router)


@app.on_event("startup")
async def startup() -> None:
    ReviewRepository().ensure_dirs()


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "llm_enabled": settings.llm_enabled,
        "storage_path": str(settings.storage_path),
    }
