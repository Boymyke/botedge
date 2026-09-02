import datetime
import json
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db.engine import get_session
from db.models import Message

router = APIRouter(prefix="/api/messages", tags=["Messages"])


class MessageUpdatePayload(BaseModel):
    content: Optional[str] = None
    pastedTexts: Optional[List[dict]] = None


@router.patch("/{message_id}")
async def update_message(
    message_id: str,
    payload: MessageUpdatePayload,
    session: AsyncSession = Depends(get_session)
):
    message = await session.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    if payload.content is not None:
        message.content = payload.content

    if payload.pastedTexts is not None:
        message.pasted_texts_json = json.dumps(payload.pastedTexts)

    message.edited_at = datetime.datetime.utcnow()
    await session.commit()
    await session.refresh(message)

    return {
        "id": message.id,
        "content": message.content,
        "pastedTexts": json.loads(message.pasted_texts_json or "[]"),
        "editedAt": message.edited_at.isoformat() if message.edited_at else None,
    }
