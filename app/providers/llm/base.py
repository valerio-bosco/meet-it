from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class SummaryResult:
    summary: str
    key_points: list[str] = field(default_factory=list)


@dataclass
class DecisionResult:
    description: str


@dataclass
class ActionItemResult:
    assignee: str
    description: str
    deadline: str | None = None


class LLMProvider(ABC):
    @abstractmethod
    def summarize(self, transcript: str) -> SummaryResult:
        """Generate a summary from a transcript."""
        ...

    @abstractmethod
    def extract_decisions(self, transcript: str) -> list[DecisionResult]:
        """Extract decisions from a transcript."""
        ...

    @abstractmethod
    def extract_action_items(self, transcript: str) -> list[ActionItemResult]:
        """Extract action items from a transcript."""
        ...

    @property
    @abstractmethod
    def name(self) -> str: ... 

    @classmethod
    @abstractmethod
    def from_settings(cls) -> LLMProvider:
        """Create an instance configured from application settings."""
        ...
