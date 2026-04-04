import assemblyai as aai

from app.providers.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)


class AssemblyAIProvider(TranscriptionProvider):
    def __init__(self, api_key: str):
        aai.settings.api_key = api_key
        self._transcriber = aai.Transcriber()

    @classmethod
    def from_settings(cls) -> "AssemblyAIProvider":
        from app.config import settings

        return cls(api_key=settings.ASSEMBLYAI_API_KEY)

    @property
    def name(self) -> str:
        return "assemblyai"

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        config = aai.TranscriptionConfig(speaker_labels=True)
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
