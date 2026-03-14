from fastapi import APIRouter, Depends

from app.config import settings
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/providers")
async def get_providers(current_user: User = Depends(get_current_user)):
    return {
        "transcription": {
            "current": settings.TRANSCRIPTION_PROVIDER.value,
            "available": ["openai_whisper", "local_whisper", "assemblyai"],
        },
        "llm": {
            "current": settings.LLM_PROVIDER.value,
            "available": ["ollama", "claude", "openai"],
        },
        "storage": {
            "current": settings.STORAGE_BACKEND.value,
            "available": ["local", "s3"],
        },
    }
