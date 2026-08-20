from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from db.engine import get_session
from db.models import UserSettings

router = APIRouter(prefix="/api/settings", tags=["Settings"])


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    timezone: Optional[str] = None


class TwilioCredentialsUpdate(BaseModel):
    sid: str
    token: str
    phone_number: str
    host: str


@router.get("")
async def get_settings(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(UserSettings).limit(1))
    settings = result.scalar_one_or_none()
    if not settings:
        settings = UserSettings(
            name="Admin",
            email="admin@voxagent.ai",
            company="VoxAgent Inc",
            timezone="UTC"
        )
        session.add(settings)
        await session.commit()
        await session.refresh(settings)

    return {
        "id": settings.id,
        "name": settings.name,
        "email": settings.email,
        "company": settings.company,
        "timezone": settings.timezone,
        "avatar_url": settings.avatar_url,
    }


@router.put("")
async def update_profile(data: ProfileUpdate, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(UserSettings).limit(1))
    settings = result.scalar_one_or_none()
    if not settings:
        raise HTTPException(status_code=404, detail="Settings not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(settings, key, value)

    await session.commit()
    await session.refresh(settings)
    return {"id": settings.id, "updated": True}
