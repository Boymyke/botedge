import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.engine import get_session
from db.models import Conversation, Message

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])


@router.get("")
async def list_conversations(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Conversation).order_by(Conversation.updated_at.desc()))
    conversations = result.scalars().all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "preview": c.preview,
            "updatedAt": c.updated_at.isoformat() if c.updated_at else None,
        }
        for c in conversations
    ]


@router.delete("/clear")
async def clear_all_conversations(session: AsyncSession = Depends(get_session)):
    await session.execute(Message.__table__.delete())
    await session.execute(Conversation.__table__.delete())
    await session.commit()
    return {"status": "success"}


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    sorted_messages = sorted(conversation.messages, key=lambda m: m.created_at)

    return {
        "id": conversation.id,
        "title": conversation.title,
        "preview": conversation.preview,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "createdAt": m.created_at.isoformat() if m.created_at else None,
                "editedAt": m.edited_at.isoformat() if m.edited_at else None,
                "attachments": json.loads(m.attachments_json or "[]"),
                "pastedTexts": json.loads(m.pasted_texts_json or "[]"),
            }
            for m in sorted_messages
        ],
    }


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str, session: AsyncSession = Depends(get_session)):
    conversation = await session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    await session.delete(conversation)
    await session.commit()
    return {"status": "success"}
