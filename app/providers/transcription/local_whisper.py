import whisper

from app.providers.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)


class LocalWhisperProvider(TranscriptionProvider):
    def __init__(self, model_size: str = "base"):
        self._model_size = model_size
        self._model = None

    @classmethod
    def from_settings(cls) -> "LocalWhisperProvider":
        return cls()

    def _get_model(self):
        if self._model is None:
            self._model = whisper.load_model(self._model_size)
        return self._model

    @property
    def name(self) -> str:
        return "local_whisper"

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        model = self._get_model()
        result = model.transcribe(audio_path)

        segments = []
        for seg in result.get("segments", []):
            segments.append(
                TranscriptionSegment(
                    start=seg["start"],
                    end=seg["end"],
                    text=seg["text"].strip(),
                )
            )

        return TranscriptionResult(text=result["text"], segments=segments)
