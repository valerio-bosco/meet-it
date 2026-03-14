from app.config import TranscriptionProviderType, settings
from app.providers.transcription.base import TranscriptionProvider


def get_transcription_provider() -> TranscriptionProvider:
    match settings.TRANSCRIPTION_PROVIDER:
        case TranscriptionProviderType.OPENAI_WHISPER:
            from app.providers.transcription.openai_whisper import OpenAIWhisperProvider

            return OpenAIWhisperProvider(api_key=settings.OPENAI_API_KEY)
        case TranscriptionProviderType.LOCAL_WHISPER:
            from app.providers.transcription.local_whisper import LocalWhisperProvider

            return LocalWhisperProvider()
        case TranscriptionProviderType.ASSEMBLYAI:
            from app.providers.transcription.assemblyai_provider import AssemblyAIProvider

            return AssemblyAIProvider(api_key=settings.ASSEMBLYAI_API_KEY)
        case _:
            raise ValueError(f"Unknown transcription provider: {settings.TRANSCRIPTION_PROVIDER}")
