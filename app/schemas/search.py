from uuid import UUID

from pydantic import BaseModel


class SearchResult(BaseModel):
    type: str  # transcript, summary, decision, action_item
    meeting_id: UUID
    meeting_title: str
    excerpt: str
    relevance: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    total: int
