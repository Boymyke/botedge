import datetime
import json
import uuid
import logging
from typing import Optional, List
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from google import genai
from google.genai import types

from config import settings
from db.engine import get_session
from db.models import Conversation, Message, MemoryItem, UserSettings
from mcp.server import get_mcp_tool_declarations, execute_mcp_tool

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["Chat"])


class Attachment(BaseModel):
    id: str
    name: str
    size: int
    type: str
    previewUrl: Optional[str] = None


class PastedText(BaseModel):
    id: str
    content: str


class ChatPayload(BaseModel):
    content: str
    attachments: Optional[List[Attachment]] = []
    pastedTexts: Optional[List[PastedText]] = []
    conversationId: Optional[str] = None


async def get_approximate_location() -> str:
    try:
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.get("http://ip-api.com/json/")
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "success":
                    return f"{data.get('city')}, {data.get('regionName')}, {data.get('country')}"
    except Exception:
        pass
    return "Unknown"


@router.post("")
async def chat_endpoint(payload: ChatPayload, session: AsyncSession = Depends(get_session)):
    conv_id = payload.conversationId
    if not conv_id:
        conv_id = f"conv-{uuid.uuid4()}"

    async with session.begin_nested():
        result = await session.execute(select(Conversation).where(Conversation.id == conv_id))
        conversation = result.scalar_one_or_none()
        if not conversation:
            conversation = Conversation(
                id=conv_id,
                title=payload.content[:50] if payload.content else "New Conversation",
                preview=payload.content[:100] if payload.content else "No preview"
            )
            session.add(conversation)
            await session.flush()
        else:
            conversation.preview = payload.content[:100] if payload.content else conversation.preview
            conversation.updated_at = datetime.datetime.utcnow()

    user_msg_id = f"msg-{uuid.uuid4()}"
    user_message = Message(
        id=user_msg_id,
        conversation_id=conv_id,
        role="user",
        content=payload.content,
        attachments_json=json.dumps([a.model_dump() for a in payload.attachments]),
        pasted_texts_json=json.dumps([p.model_dump() for p in payload.pastedTexts]),
    )
    session.add(user_message)
    await session.flush()

    history_result = await session.execute(
        select(Message)
        .where(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
    )
    history_messages = history_result.scalars().all()

    contents = []
    for msg in history_messages:
        role = "user" if msg.role == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg.content)]))

    tools = await get_mcp_tool_declarations()

    mem_result = await session.execute(select(MemoryItem))
    memories = mem_result.scalars().all()
    memories_str = "\n".join([f"- {m.key}: {m.value}" for m in memories]) if memories else "None"

    user_result = await session.execute(select(UserSettings).limit(1))
    user = user_result.scalar_one_or_none()
    user_info = f"Name: {user.name}, Timezone: {user.timezone}" if user else "None"

    current_time = datetime.datetime.now().strftime("%A, %B %d, %Y %I:%M %p")
    location = await get_approximate_location()

    system_prompt = (
        "You are BOTEDGE, a premium AI assistant.\n\n"
        f"--- CONTEXT ---\n"
        f"Current Time: {current_time}\n"
        f"Location: {location}\n"
        f"User Profile: {user_info}\n"
        f"Long-term Memories:\n{memories_str}\n"
        f"---------------\n\n"
        "You can use MCP tools to control screen, search web, interact with files, maps, slack, whatsapp, etc.\n\n"
        "CRITICAL RULE: Never hallucinate or guess parameter values, email IDs, dates, or database records. "
        "If you do not have a specific ID, do not make it up. If a tool call fails, returns an error, or yields "
        "no results, clearly explain the issue or state that you do not know instead of inventing facts.\n\n"
        "FILE OPENER RULE: Whenever you take a screenshot or reference a local file, always provide the user with markdown links to open it or reveal it in Finder using these exact URLs:\n"
        "- Open: http://localhost:8000/api/uploads/open?path={filename}\n"
        "- Reveal in Finder: http://localhost:8000/api/uploads/open?path={filename}&reveal=true"
    )

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=tools if tools else None,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
    )

    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=contents,
            config=config,
        )

        current_contents = list(contents)
        loop_count = 0
        max_loops = 5

        while response.function_calls and loop_count < max_loops:
            loop_count += 1
            model_turn = response.candidates[0].content
            tool_parts = []
            for call in response.function_calls:
                tool_name = call.name
                args = call.args or {}
                tool_result = await execute_mcp_tool(tool_name, args)
                tool_parts.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=tool_name,
                            id=call.id,
                            response={"result": tool_result}
                        )
                    )
                )

            tool_turn = types.Content(role="user", parts=tool_parts)
            current_contents.extend([model_turn, tool_turn])

            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=current_contents,
                config=config,
            )

        assistant_content = response.text or ""

    except Exception as e:
        logger.error(f"Gemini API invocation failed: {e}")
        assistant_content = f"Error communicating with Gemini: {e}"

    assistant_msg_id = f"msg-{uuid.uuid4()}"
    assistant_message = Message(
        id=assistant_msg_id,
        conversation_id=conv_id,
        role="assistant",
        content=assistant_content,
        attachments_json="[]",
        pasted_texts_json="[]",
    )
    session.add(assistant_message)
    await session.commit()

    return {
        "conversationId": conv_id,
        "message": {
            "id": assistant_msg_id,
            "role": "assistant",
            "content": assistant_message.content,
            "createdAt": assistant_message.created_at.isoformat(),
        },
    }
