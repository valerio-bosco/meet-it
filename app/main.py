from fastapi import FastAPI

from app.api import api_router
from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(api_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
