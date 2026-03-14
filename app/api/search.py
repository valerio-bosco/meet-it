from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_async_session
from app.models.user import User
from app.schemas.search import SearchResponse
from app.services.search_service import search_meetings

router = APIRouter()


@router.get("", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1, max_length=500),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session),
):
    results = await search_meetings(session, q, current_user.id, limit)
    return SearchResponse(query=q, results=results, total=len(results))
