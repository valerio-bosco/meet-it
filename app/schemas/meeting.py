from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.schemas.action_item import ActionItemResponse
from app.schemas.decision import DecisionResponse
from app.schemas.summary import SummaryResponse
from app.schemas.transcript import TranscriptResponse


class ParticipantResponse(BaseModel):
    id: UUID
    name: str
    email: str | None = None

    model_config = {"from_attributes": True}


class MeetingCreate(BaseModel):
    title: str
    date: datetime
    participants: list[str] = []
    source: str | None = None


class MeetingListItem(BaseModel):
    id: UUID
    title: str
    date: datetime
    source: str | None
    status: str
    created_at: datetime
    participants: list[ParticipantResponse] = []

    model_config = {"from_attributes": True}


class MeetingDetail(BaseModel):
    id: UUID
    title: str
    date: datetime
    source: str | None
    status: str
    error_message: str | None
    created_at: datetime
    updated_at: datetime
    participants: list[ParticipantResponse] = []
    transcript: TranscriptResponse | None = None
    summary: SummaryResponse | None = None
    decisions: list[DecisionResponse] = []
    action_items: list[ActionItemResponse] = []

    model_config = {"from_attributes": True}


class PaginatedMeetings(BaseModel):
    items: list[MeetingListItem]
    total: int
    page: int
    per_page: int
