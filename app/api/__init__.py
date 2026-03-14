from fastapi import APIRouter

from app.api.actions import router as actions_router
from app.api.auth import router as auth_router
from app.api.decisions import router as decisions_router
from app.api.meetings import router as meetings_router
from app.api.search import router as search_router
from app.api.settings import router as settings_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(meetings_router, prefix="/meetings", tags=["meetings"])
api_router.include_router(decisions_router, prefix="/decisions", tags=["decisions"])
api_router.include_router(actions_router, prefix="/actions", tags=["actions"])
api_router.include_router(search_router, prefix="/search", tags=["search"])
api_router.include_router(settings_router, prefix="/settings", tags=["settings"])
