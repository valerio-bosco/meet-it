import json

import httpx

from app.providers.llm.base import (
    ActionItemResult,
    DecisionResult,
    LLMProvider,
    SummaryResult,
)

SUMMARIZE_PROMPT = """\
You are analyzing a meeting transcript. Generate a concise summary and key points.

Return ONLY valid JSON in this exact format:
{
  "summary": "2-4 paragraph summary of the meeting",
  "key_points": ["point 1", "point 2", "..."]
}

Transcript:
"""

DECISIONS_PROMPT = """\
Extract all decisions made during this meeting. A decision is a concrete choice \
or agreement reached by the participants.

Return ONLY valid JSON in this exact format:
{
  "decisions": [
    {"description": "description of the decision"}
  ]
}

If no decisions were made, return: {"decisions": []}

Transcript:
"""

ACTION_ITEMS_PROMPT = """\
Extract all action items (tasks assigned to people) from this meeting. \
Include who is responsible and any mentioned deadlines.

Return ONLY valid JSON in this exact format:
{
  "action_items": [
    {"assignee": "person name", "description": "task description", "deadline": "YYYY-MM-DD or null"}
  ]
}

If no action items were found, return: {"action_items": []}

Transcript:
"""


class OllamaLLMProvider(LLMProvider):
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3"):
        self._base_url = base_url.rstrip("/")
        self._model = model

    @classmethod
    def from_settings(cls) -> "OllamaLLMProvider":
        from app.config import settings

        return cls(base_url=settings.OLLAMA_BASE_URL, model=settings.OLLAMA_MODEL)

    @property
    def name(self) -> str:
        return "ollama"

    def _call(self, prompt: str, transcript: str) -> str:
        response = httpx.post(
            f"{self._base_url}/api/chat",
            json={
                "model": self._model,
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": transcript},
                ],
                "stream": False,
                "format": "json",
            },
            timeout=600.0,
        )
        response.raise_for_status()
        return response.json()["message"]["content"]

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(text)

    def summarize(self, transcript: str) -> SummaryResult:
        raw = self._call(SUMMARIZE_PROMPT, transcript)
        data = self._parse_json(raw)
        return SummaryResult(
            summary=data["summary"],
            key_points=data.get("key_points", []),
        )

    def extract_decisions(self, transcript: str) -> list[DecisionResult]:
        raw = self._call(DECISIONS_PROMPT, transcript)
        data = self._parse_json(raw)
        return [DecisionResult(description=d["description"]) for d in data.get("decisions", [])]

    def extract_action_items(self, transcript: str) -> list[ActionItemResult]:
        raw = self._call(ACTION_ITEMS_PROMPT, transcript)
        data = self._parse_json(raw)
        return [
            ActionItemResult(
                assignee=item["assignee"],
                description=item["description"],
                deadline=item.get("deadline"),
            )
            for item in data.get("action_items", [])
        ]
