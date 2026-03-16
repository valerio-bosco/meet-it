import asyncio
import json
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.dependencies import get_current_user
from app.database import get_async_session
from app.models.user import User
from app.providers.storage import get_storage_provider
from app.schemas.meeting import MeetingDetail, MeetingListItem, PaginatedMeetings
from app.services.meeting_service import (
    create_meeting,
    delete_meeting,
    get_meeting,
    list_meetings,
)
from app.workers.tasks import process_meeting

router = APIRouter()

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".mp4"}


@router.post("", response_model=MeetingListItem, status_code=status.HTTP_201_CREATED)
async def upload_meeting(
    file: UploadFile = File(...),
    metadata: str = Form(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    """Upload a meeting recording with metadata.

    metadata should be a JSON string with: title, date, participants (list), source (optional)
    """
    # Validate file extension
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Parse metadata
    try:
        meta = json.loads(metadata)
    except json.JSONDecodeError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid metadata JSON")

    title = meta.get("title")
    date_raw = meta.get("date")
    if not title or not date_raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="title and date are required"
        )

    from datetime import datetime as dt

    try:
        date = dt.fromisoformat(date_raw.replace("Z", "+00:00")) if isinstance(date_raw, str) else date_raw
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid date format. Use ISO 8601."
        )

    # Read file content
    file_data = await file.read()
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(file_data) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    # Store file (blocking I/O in thread)
    storage = get_storage_provider()
    storage_path = f"meetings/{uuid.uuid4()}{ext}"
    # idea di usare asyncio.to_thread per evitare di bloccare l'event loop durante l'operazione di I/O del file system (non ci avevo mai effettivmamente pensato)
    await asyncio.to_thread(storage.save, file_data, storage_path)

    # Create meeting record
    meeting = await create_meeting(
        session=session,
        title=title,
        date=date,
        participants=meta.get("participants", []),
        source=meta.get("source"),
        audio_path=storage_path,
        user_id=current_user.id,
    )

    # Queue background processing
    process_meeting.delay(str(meeting.id))

    return meeting


@router.get("", response_model=PaginatedMeetings)
async def list_all_meetings(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status_filter: str | None = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    meetings, total = await list_meetings(session, current_user.id, page, per_page, status_filter)
    return PaginatedMeetings(items=meetings, total=total, page=page, per_page=per_page)


@router.get("/{meeting_id}", response_model=MeetingDetail)
async def get_meeting_detail(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    meeting = await get_meeting(session, meeting_id, current_user.id)
    if meeting is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")
    return meeting


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_meeting(
    meeting_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    deleted = await delete_meeting(session, meeting_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")
