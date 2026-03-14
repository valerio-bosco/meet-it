from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class SummaryResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    text: str
    key_points: list | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
