import json

from anthropic import Anthropic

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


class ClaudeLLMProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self._client = Anthropic(api_key=api_key)
        self._model = model

    @classmethod
    def from_settings(cls) -> "ClaudeLLMProvider":
        from app.config import settings

        return cls(api_key=settings.ANTHROPIC_API_KEY)

    @property
    def name(self) -> str:
        return "claude"

    def _call(self, prompt: str, transcript: str) -> str:
        response = self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt + transcript}],
        )
        return response.content[0].text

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
