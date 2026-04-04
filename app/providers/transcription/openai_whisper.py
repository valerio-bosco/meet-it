from pathlib import Path

from openai import OpenAI

from app.providers.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)


class OpenAIWhisperProvider(TranscriptionProvider):
    def __init__(self, api_key: str, model: str = "whisper-1", language: str = ""):
        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._language = language or None

    @classmethod
    def from_settings(cls) -> "OpenAIWhisperProvider":
        from app.config import settings

        return cls(api_key=settings.OPENAI_API_KEY, language=settings.TRANSCRIPTION_LANGUAGE)

    @property
    def name(self) -> str:
        return "openai_whisper"

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        with open(audio_path, "rb") as audio_file:
            kwargs = dict(
                model=self._model,
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )
            if self._language:
                kwargs["language"] = self._language
            response = self._client.audio.transcriptions.create(**kwargs)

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
