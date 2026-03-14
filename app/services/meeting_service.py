import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.meeting import Meeting, MeetingParticipant, Participant


async def create_meeting(
    session: AsyncSession,
    title: str,
    date: datetime,
    participants: list[str],
    source: str | None,
    audio_path: str,
    user_id: uuid.UUID,
) -> Meeting:
    meeting = Meeting(
        title=title,
        date=date,
        source=source,
        audio_file_path=audio_path,
        status="uploaded",
        created_by=user_id,
    )
    session.add(meeting)
    await session.flush()

    for name in participants:
        result = await session.execute(select(Participant).where(Participant.name == name))
        participant = result.scalar_one_or_none()
        if participant is None:
            participant = Participant(name=name)
            session.add(participant)
            await session.flush()

        link = MeetingParticipant(meeting_id=meeting.id, participant_id=participant.id)
        session.add(link)

    await session.commit()
    await session.refresh(meeting)
    return meeting


async def get_meeting(session: AsyncSession, meeting_id: uuid.UUID, user_id: uuid.UUID) -> Meeting | None:
    result = await session.execute(
        select(Meeting).where(Meeting.id == meeting_id, Meeting.created_by == user_id)
    )
    return result.scalar_one_or_none()


async def list_meetings(
    session: AsyncSession,
    user_id: uuid.UUID,
    page: int = 1,
    per_page: int = 20,
    status: str | None = None,
) -> tuple[list[Meeting], int]:
    query = select(Meeting).where(Meeting.created_by == user_id)
    count_query = select(func.count()).select_from(Meeting).where(Meeting.created_by == user_id)

    if status:
        query = query.where(Meeting.status == status)
        count_query = count_query.where(Meeting.status == status)

    query = query.order_by(Meeting.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await session.execute(query)
    meetings = list(result.scalars().all())

    count_result = await session.execute(count_query)
    total = count_result.scalar()

    return meetings, total


async def delete_meeting(session: AsyncSession, meeting_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    meeting = await get_meeting(session, meeting_id, user_id)
    if meeting is None:
        return False
    await session.delete(meeting)
    await session.commit()
    return True
