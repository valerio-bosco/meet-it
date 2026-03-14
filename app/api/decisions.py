import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_async_session
from app.models.decision import Decision
from app.models.meeting import Meeting
from app.models.user import User
from app.schemas.decision import DecisionResponse, PaginatedDecisions

router = APIRouter()


@router.get("", response_model=PaginatedDecisions)
async def list_decisions(
    meeting_id: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    query = (
        select(Decision)
        .join(Meeting, Meeting.id == Decision.meeting_id)
        .where(Meeting.created_by == current_user.id)
    )
    count_query = (
        select(func.count())
        .select_from(Decision)
        .join(Meeting, Meeting.id == Decision.meeting_id)
        .where(Meeting.created_by == current_user.id)
    )

    if meeting_id:
        query = query.where(Decision.meeting_id == meeting_id)
        count_query = count_query.where(Decision.meeting_id == meeting_id)

    query = query.order_by(Decision.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await session.execute(query)
    items = list(result.scalars().all())

    total = (await session.execute(count_query)).scalar()

    return PaginatedDecisions(items=items, total=total, page=page, per_page=per_page)


@router.get("/{decision_id}", response_model=DecisionResponse)
async def get_decision(
    decision_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(Decision)
        .join(Meeting, Meeting.id == Decision.meeting_id)
        .where(Decision.id == decision_id, Meeting.created_by == current_user.id)
    )
    decision = result.scalar_one_or_none()
    if decision is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision not found")
    return decision
