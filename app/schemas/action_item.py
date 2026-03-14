from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ActionItemResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    assignee: str
    description: str
    deadline: datetime | None = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ActionItemUpdate(BaseModel):
    status: str | None = None
    deadline: datetime | None = None


class PaginatedActionItems(BaseModel):
    items: list[ActionItemResponse]
    total: int
    page: int
    per_page: int
