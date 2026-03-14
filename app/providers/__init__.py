from app.config import settings
from app.providers.llm import get_llm_provider
from app.providers.storage import get_storage_provider
from app.providers.transcription import get_transcription_provider


def get_providers():
    return {
        "transcription": get_transcription_provider(),
        "llm": get_llm_provider(),
        "storage": get_storage_provider(),
    }
