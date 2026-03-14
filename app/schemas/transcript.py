from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class TranscriptResponse(BaseModel):
    id: UUID
    meeting_id: UUID
    text: str
    segments: dict | list | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
