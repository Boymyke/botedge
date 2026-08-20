import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Response, Query
from fastapi.responses import HTMLResponse
import base64
import asyncio
from sqlalchemy import select

from config import settings
from services.twilio_handler import TwilioHandler
from services.gemini_live import GeminiLive
from mcp.server import get_mcp_tool_declarations, mcp_tool_mapping
from db.engine import async_session
from db.models import Agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/webhooks", tags=["Webhooks"])


@router.post("/twilio/inbound")
async def twilio_inbound():
    host = settings.TWILIO_APP_HOST or "localhost:8000"
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say>Connecting to Gemini Live.</Say>
    <Connect>
        <Stream url="wss://{host}/api/webhooks/twilio/stream" />
    </Connect>
</Response>"""
    return Response(content=twiml, media_type="application/xml")


@router.websocket("/twilio/stream")
async def twilio_stream(websocket: WebSocket):
    await websocket.accept()
    logger.info("Twilio media stream WebSocket connected")

    handler = TwilioHandler(
        gemini_api_key=settings.GEMINI_API_KEY,
        model=settings.MODEL
    )
    try:
        await handler.handle_media_stream(websocket)
    except Exception as e:
        logger.error(f"Twilio stream error: {e}", exc_info=True)
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
        logger.info("Twilio media stream WebSocket closed")


@router.websocket("/ws/live")
async def websocket_live_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("Live Assistant WebSocket connected")

    audio_input_queue = asyncio.Queue()
    video_input_queue = asyncio.Queue()
    text_input_queue = asyncio.Queue()

    async def audio_output_callback(data):
        await websocket.send_bytes(data)

    async def audio_interrupt_callback():
        pass

    gemini_client = GeminiLive(
        api_key=settings.GEMINI_API_KEY,
        model=settings.MODEL,
        input_sample_rate=16000,
        tools=get_mcp_tool_declarations(),
        tool_mapping=mcp_tool_mapping
    )

    async with async_session() as session:
        result = await session.execute(
            select(Agent).where(Agent.is_active == True).limit(1)
        )
        agent = result.scalar_one_or_none()

    system_prompt = agent.system_prompt if agent else None
    voice_name = agent.voice_name if agent else None
    greeting = agent.greeting if agent else "Hello! How can I help you today?"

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
            logger.info("Live Assistant disconnected")
        except Exception as e:
            logger.error(f"Error receiving from client: {e}")

    receive_task = asyncio.create_task(receive_from_client())

    async def run_session():
        async for event in gemini_client.start_session(
            audio_input_queue=audio_input_queue,
            video_input_queue=video_input_queue,
            text_input_queue=text_input_queue,
            audio_output_callback=audio_output_callback,
            audio_interrupt_callback=audio_interrupt_callback,
            system_instruction=system_prompt,
            voice_name=voice_name
        ):
            if event:
                await websocket.send_json(event)

    try:
        await text_input_queue.put(greeting)
        await run_session()
    except Exception as e:
        logger.error(f"Error in Gemini session: {e}")
    finally:
        receive_task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass
