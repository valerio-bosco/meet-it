import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_async_session
from app.models.action_item import ActionItem
from app.models.meeting import Meeting
from app.models.user import User
from app.schemas.action_item import ActionItemResponse, ActionItemUpdate, PaginatedActionItems

router = APIRouter()


@router.get("", response_model=PaginatedActionItems)
async def list_action_items(
    meeting_id: uuid.UUID | None = Query(None),
    assignee: str | None = Query(None),
    action_status: str | None = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    query = (
        select(ActionItem)
        .join(Meeting, Meeting.id == ActionItem.meeting_id)
        .where(Meeting.created_by == current_user.id)
    )
    count_query = (
        select(func.count())
        .select_from(ActionItem)
        .join(Meeting, Meeting.id == ActionItem.meeting_id)
        .where(Meeting.created_by == current_user.id)
    )

    if meeting_id:
        query = query.where(ActionItem.meeting_id == meeting_id)
        count_query = count_query.where(ActionItem.meeting_id == meeting_id)
    if assignee:
        query = query.where(ActionItem.assignee == assignee)
        count_query = count_query.where(ActionItem.assignee == assignee)
    if action_status:
        query = query.where(ActionItem.status == action_status)
        count_query = count_query.where(ActionItem.status == action_status)

    query = query.order_by(ActionItem.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await session.execute(query)
    items = list(result.scalars().all())

    total = (await session.execute(count_query)).scalar()

    return PaginatedActionItems(items=items, total=total, page=page, per_page=per_page)


@router.get("/{action_id}", response_model=ActionItemResponse)
async def get_action_item(
    action_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(ActionItem)
        .join(Meeting, Meeting.id == ActionItem.meeting_id)
        .where(ActionItem.id == action_id, Meeting.created_by == current_user.id)
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action item not found")
    return item


@router.patch("/{action_id}", response_model=ActionItemResponse)
async def update_action_item(
    action_id: uuid.UUID,
    body: ActionItemUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    result = await session.execute(
        select(ActionItem)
        .join(Meeting, Meeting.id == ActionItem.meeting_id)
        .where(ActionItem.id == action_id, Meeting.created_by == current_user.id)
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action item not found")

    valid_statuses = {"pending", "completed", "cancelled"}
    if body.status is not None:
        if body.status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Allowed: {', '.join(valid_statuses)}",
            )
        item.status = body.status
    if body.deadline is not None:
        item.deadline = body.deadline

    await session.commit()
    await session.refresh(item)
    return item
