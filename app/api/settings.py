from fastapi import APIRouter, Depends

from app.config import settings
from app.core.dependencies import get_current_user
from app.models.user import User
from app.providers.llm.base import LLMProvider
from app.providers.registry import registry
from app.providers.storage.base import StorageProvider
from app.providers.transcription.base import TranscriptionProvider

router = APIRouter()


@router.get("/providers")
async def get_providers(current_user: User = Depends(get_current_user)):
    return {
        "transcription": {
            "current": settings.TRANSCRIPTION_PROVIDER.value,
            "available": registry.available(TranscriptionProvider),
        },
        "llm": {
            "current": settings.LLM_PROVIDER.value,
            "available": registry.available(LLMProvider),
        },
        "storage": {
            "current": settings.STORAGE_BACKEND.value,
            "available": registry.available(StorageProvider),
        },
    }
