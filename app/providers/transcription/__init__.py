from app.config import settings
from app.providers.registry import registry
from app.providers.transcription.base import TranscriptionProvider

registry.register(
    TranscriptionProvider, "openai_whisper",
    "app.providers.transcription.openai_whisper", "OpenAIWhisperProvider",
)
registry.register(
    TranscriptionProvider, "local_whisper",
    "app.providers.transcription.local_whisper", "LocalWhisperProvider",
)
registry.register(
    TranscriptionProvider, "assemblyai",
    "app.providers.transcription.assemblyai_provider", "AssemblyAIProvider",
)


def get_transcription_provider() -> TranscriptionProvider:
    return registry.resolve(TranscriptionProvider, settings.TRANSCRIPTION_PROVIDER.value)
