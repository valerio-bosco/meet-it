import assemblyai as aai

from app.providers.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)


class AssemblyAIProvider(TranscriptionProvider):
    def __init__(self, api_key: str, language: str = ""):
        aai.settings.api_key = api_key
        self._transcriber = aai.Transcriber()
        self._language = language or None

    @classmethod
    def from_settings(cls) -> "AssemblyAIProvider":
        from app.config import settings

        return cls(api_key=settings.ASSEMBLYAI_API_KEY, language=settings.TRANSCRIPTION_LANGUAGE)

    @property
    def name(self) -> str:
        return "assemblyai"

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        config_kwargs = dict(speaker_labels=True)
        if self._language:
            config_kwargs["language_code"] = self._language
        config = aai.TranscriptionConfig(**config_kwargs)
        transcript = self._transcriber.transcribe(audio_path, config=config)

        if transcript.status == aai.TranscriptStatus.error:
            raise RuntimeError(f"AssemblyAI transcription failed: {transcript.error}")

        segments = []
        for utterance in transcript.utterances or []:
            segments.append(
                TranscriptionSegment(
                    start=utterance.start / 1000.0,
                    end=utterance.end / 1000.0,
                    text=utterance.text,
                    speaker=utterance.speaker,
                )
            )

        return TranscriptionResult(text=transcript.text, segments=segments)
