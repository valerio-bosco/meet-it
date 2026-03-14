import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Participant(Base):
    __tablename__ = "participants"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)


class MeetingParticipant(Base):
    __tablename__ = "meeting_participants"

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("meetings.id", ondelete="CASCADE"), primary_key=True
    )
    participant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True
    )


class Meeting(Base):
    __tablename__ = "meetings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500))
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="uploaded")
    audio_file_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    participants: Mapped[list["Participant"]] = relationship(
        secondary="meeting_participants", lazy="selectin"
    )
    transcript: Mapped["Transcript | None"] = relationship(
        back_populates="meeting", uselist=False, lazy="selectin"
    )
    summary: Mapped["Summary | None"] = relationship(
        back_populates="meeting", uselist=False, lazy="selectin"
    )
    decisions: Mapped[list["Decision"]] = relationship(
        back_populates="meeting", lazy="selectin"
    )
    action_items: Mapped[list["ActionItem"]] = relationship(
        back_populates="meeting", lazy="selectin"
    )


# Avoid circular import issues — these are resolved at runtime by SQLAlchemy
from app.models.action_item import ActionItem  # noqa: E402
from app.models.decision import Decision  # noqa: E402
from app.models.summary import Summary  # noqa: E402
from app.models.transcript import Transcript  # noqa: E402
