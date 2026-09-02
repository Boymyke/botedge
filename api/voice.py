import asyncio
import base64
import json
import logging
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

import httpx
from config import settings
from services.gemini_live import GeminiLive
from mcp.server import get_mcp_tool_declarations, mcp_tool_mapping
from db.engine import async_session
from db.models import UserSettings, MemoryItem

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/voice", tags=["Voice"])


@router.post("/session")
async def create_voice_session():
    return {
        "status": "success",
        "sessionId": f"voice-session-{uuid.uuid4()}",
        "url": "/ws/voice/stream"
    }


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


@router.websocket("/stream")
async def voice_websocket_stream(websocket: WebSocket):
    await websocket.accept()

    audio_input_queue = asyncio.Queue()
    video_input_queue = asyncio.Queue()
    text_input_queue = asyncio.Queue()

    async def audio_output_callback(data):
        await websocket.send_bytes(data)

    async def audio_interrupt_callback():
        pass

    tools = await get_mcp_tool_declarations()

    gemini_client = GeminiLive(
        api_key=settings.GEMINI_API_KEY,
        model=settings.MODEL,
        input_sample_rate=16000,
        tools=tools,
        tool_mapping=mcp_tool_mapping
    )

    async with async_session() as session:
        result = await session.execute(select(UserSettings).limit(1))
        user = result.scalar_one_or_none()
        mem_result = await session.execute(select(MemoryItem))
        memories = mem_result.scalars().all()
        memories_str = "\n".join([f"- {m.key}: {m.value}" for m in memories]) if memories else "None"

    import datetime
    current_time = datetime.datetime.now().strftime("%A, %B %d, %Y %I:%M %p")
    location = await get_approximate_location()
    user_info = f"Name: {user.name}, Timezone: {user.timezone}" if user else "None"

    system_prompt = (
        "You are BOTEDGE, a voice assistant with access to MCP tools. Be brief and direct.\n\n"
        f"--- CONTEXT ---\n"
        f"Current Time: {current_time}\n"
        f"Location: {location}\n"
        f"User Profile: {user_info}\n"
        f"Long-term Memories:\n{memories_str}\n"
        f"---------------\n\n"
        "CRITICAL RULE: Never hallucinate or guess parameter values, email IDs, dates, or database records. "
        "If you do not have a specific ID, do not make it up. If a tool call fails, returns an error, or yields "
        "no results, clearly explain the issue or state that you do not know instead of inventing facts.\n\n"
        "FILE OPENER RULE: Whenever you take a screenshot or reference a local file, always provide the user with markdown links to open it or reveal it in Finder using these exact URLs:\n"
        "- Open: http://localhost:8000/api/uploads/open?path={filename}\n"
        "- Reveal in Finder: http://localhost:8000/api/uploads/open?path={filename}&reveal=true"
    )

    user_name = user.name if user else "User"
    greeting = f"Hello {user_name}! This is BOTEDGE, how can I help you today?"

    async def receive_from_client():
        try:
            while True:
                message = await websocket.receive()
                if message.get("bytes"):
                    await audio_input_queue.put(message["bytes"])
                elif message.get("text"):
                    text = message["text"]
                    try:
                        payload = json.loads(text)
                        if isinstance(payload, dict) and payload.get("type") == "image":
                            image_data = base64.b64decode(payload["data"])
                            await video_input_queue.put(image_data)
                            continue
                    except json.JSONDecodeError:
                        pass
                    await text_input_queue.put(text)
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"Error receiving from voice client: {e}")

    receive_task = asyncio.create_task(receive_from_client())

    async def run_session():
        async for event in gemini_client.start_session(
            audio_input_queue=audio_input_queue,
            video_input_queue=video_input_queue,
            text_input_queue=text_input_queue,
            audio_output_callback=audio_output_callback,
            audio_interrupt_callback=audio_interrupt_callback,
            system_instruction=system_prompt,
            voice_name="Charon"
        ):
            if event:
                await websocket.send_json(event)

    try:
        await text_input_queue.put(greeting)
        await run_session()
    except Exception as e:
        logger.error(f"Error in Gemini voice session: {e}")
    finally:
        receive_task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass
