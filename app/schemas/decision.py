from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DecisionResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    description: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PaginatedDecisions(BaseModel):
    items: list[DecisionResponse]
    total: int
    page: int
    per_page: int
