from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.database import get_async_session
from app.models.user import User
from app.providers.llm import get_llm_provider
from app.providers.llm.base import LLMProvider
from app.providers.storage import get_storage_provider
from app.providers.storage.base import StorageProvider
from app.providers.transcription import get_transcription_provider
from app.providers.transcription.base import TranscriptionProvider

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_async_session),
) -> User:
    payload = decode_token(token)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    try:
        user_id = UUID(payload["sub"])
    except (KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


def get_storage() -> StorageProvider:
    return get_storage_provider()


def get_llm() -> LLMProvider:
    return get_llm_provider()


def get_transcription() -> TranscriptionProvider:
    return get_transcription_provider()
