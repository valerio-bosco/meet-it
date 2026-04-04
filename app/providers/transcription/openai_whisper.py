from pathlib import Path

from openai import OpenAI

from app.providers.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)


class OpenAIWhisperProvider(TranscriptionProvider):
    def __init__(self, api_key: str, model: str = "whisper-1"):
        self._client = OpenAI(api_key=api_key)
        self._model = model

    @classmethod
    def from_settings(cls) -> "OpenAIWhisperProvider":
        from app.config import settings

        return cls(api_key=settings.OPENAI_API_KEY)

    @property
    def name(self) -> str:
        return "openai_whisper"

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        with open(audio_path, "rb") as audio_file:
            response = self._client.audio.transcriptions.create(
                model=self._model,
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        segments = []
        for seg in getattr(response, "segments", []) or []:
            segments.append(
                TranscriptionSegment(
                    start=seg.get("start", 0),
                    end=seg.get("end", 0),
                    text=seg.get("text", "").strip(),
                )
            )

        return TranscriptionResult(text=response.text, segments=segments)
