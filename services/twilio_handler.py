import asyncio
import base64
import json
import logging
import audioop
import datetime
from sqlalchemy import select

from services.gemini_live import GeminiLive
from db.engine import async_session
from db.models import CallLog, Transcript, PhoneNumber, Agent
from mcp.server import get_mcp_tool_declarations, mcp_tool_mapping

logger = logging.getLogger(__name__)


class TwilioHandler:
    def __init__(self, gemini_api_key, model):
        self.gemini_client = GeminiLive(
            api_key=gemini_api_key,
            model=model,
            input_sample_rate=16000,
            tools=get_mcp_tool_declarations(),
            tool_mapping=mcp_tool_mapping
        )
        self.stream_sid = None
        self.call_log_id = None
        self.system_prompt = None
        self.voice_name = None

    async def save_call_start(self, call_sid, phone_number):
        async with async_session() as session:
            result = await session.execute(
                select(PhoneNumber).where(PhoneNumber.number == phone_number)
            )
            phone = result.scalar_one_or_none()
            agent_id = phone.agent_id if phone else None

            if agent_id:
                agent_res = await session.execute(
                    select(Agent).where(Agent.id == agent_id)
                )
                agent = agent_res.scalar_one_or_none()
                if agent:
                    self.system_prompt = agent.system_prompt
                    self.voice_name = agent.voice_name

            call = CallLog(
                call_sid=call_sid,
                phone_number=phone_number,
                caller_number="",
                agent_id=agent_id,
                direction="inbound",
                status="active",
                duration=0,
                channel="twilio"
            )
            session.add(call)
            await session.commit()
            self.call_log_id = call.id

    async def save_transcript_segment(self, speaker, text, timestamp):
        if not self.call_log_id:
            return
        async with async_session() as session:
            segment = Transcript(
                call_id=self.call_log_id,
                speaker=speaker,
                text=text,
                timestamp=timestamp
            )
            session.add(segment)
            await session.commit()

    async def save_call_end(self, duration):
        if not self.call_log_id:
            return
        async with async_session() as session:
            call = await session.get(CallLog, self.call_log_id)
            if call:
                call.status = "completed"
                call.duration = duration
                await session.commit()

    async def handle_media_stream(self, websocket):
        audio_input_queue = asyncio.Queue()
        video_input_queue = asyncio.Queue()
        text_input_queue = asyncio.Queue()

        MULAW_FRAME_SIZE = 160
        output_buffer = bytearray()

        async def send_buffered_audio(websocket, stream_sid):
            nonlocal output_buffer
            while len(output_buffer) >= MULAW_FRAME_SIZE:
                frame = bytes(output_buffer[:MULAW_FRAME_SIZE])
                del output_buffer[:MULAW_FRAME_SIZE]
                payload = base64.b64encode(frame).decode("utf-8")
                message = {
                    "event": "media",
                    "streamSid": stream_sid,
                    "media": {"payload": payload},
                }
                await websocket.send_text(json.dumps(message))

        output_resample_state_1 = None
        output_resample_state_2 = None

        async def audio_output_callback(data):
            nonlocal output_buffer, output_resample_state_1, output_resample_state_2
            if not self.stream_sid:
                return

            try:
                intermediate, output_resample_state_1 = audioop.ratecv(
                    data, 2, 1, 24000, 16000, output_resample_state_1
                )
                resampled_data, output_resample_state_2 = audioop.ratecv(
                    intermediate, 2, 1, 16000, 8000, output_resample_state_2
                )
                mulaw_data = audioop.lin2ulaw(resampled_data, 2)
                output_buffer.extend(mulaw_data)
                await send_buffered_audio(websocket, self.stream_sid)
            except Exception as e:
                logger.error(f"Error sending audio to Twilio: {e}")

        async def audio_interrupt_callback():
            nonlocal output_buffer
            output_buffer.clear()
            if self.stream_sid:
                await websocket.send_text(json.dumps({
                    "event": "clear",
                    "streamSid": self.stream_sid
                }))

        INPUT_BUFFER_SIZE = 4800
        input_buffer = bytearray()
        resample_state = None
        silence_counter = 0
        speech_active = False
        SILENCE_THRESHOLD = 1200
        SILENCE_CHUNKS_FOR_END = 3

        gemini_task = asyncio.create_task(self._run_gemini_session(
            audio_input_queue, video_input_queue, text_input_queue,
            audio_output_callback, audio_interrupt_callback
        ))

        start_time = datetime.datetime.utcnow()

        try:
            async for message in websocket.iter_text():
                data = json.loads(message)
                event = data.get("event")

                if event == "start":
                    self.stream_sid = data["start"]["streamSid"]
                    call_sid = data["start"].get("callSid", "unknown")
                    phone_number = data["start"].get("customParameters", {}).get("phone_number", "+15553456789")
                    await self.save_call_start(call_sid, phone_number)
                    await text_input_queue.put("Greet the caller and ask how you can help them.")
                elif event == "media":
                    payload = data["media"]["payload"]
                    mulaw_data = base64.b64decode(payload)
                    pcm_data = audioop.ulaw2lin(mulaw_data, 2)
                    resampled_data, resample_state = audioop.ratecv(
                        pcm_data, 2, 1, 8000, 16000, resample_state
                    )
                    input_buffer.extend(resampled_data)
                    if len(input_buffer) >= INPUT_BUFFER_SIZE:
                        chunk_bytes = bytes(input_buffer)
                        import struct
                        samples = struct.unpack(f'<{len(chunk_bytes)//2}h', chunk_bytes)
                        avg_amplitude = sum(abs(s) for s in samples) / len(samples)
                        input_buffer.clear()
                        if avg_amplitude > SILENCE_THRESHOLD:
                            if not speech_active:
                                speech_active = True
                                silence_counter = 0
                                await audio_input_queue.put(b"__ACTIVITY_START__")
                            silence_counter = 0
                            await audio_input_queue.put(chunk_bytes)
                        else:
                            if speech_active:
                                await audio_input_queue.put(chunk_bytes)
                                silence_counter += 1
                                if silence_counter >= SILENCE_CHUNKS_FOR_END:
                                    speech_active = False
                                    silence_counter = 0
                                    await audio_input_queue.put(b"__ACTIVITY_END__")
                elif event == "stop":
                    break
        except Exception as e:
            logger.error(f"Error in Twilio handler loop: {e}")
        finally:
            duration = int((datetime.datetime.utcnow() - start_time).total_seconds())
            await self.save_call_end(duration)
            gemini_task.cancel()

    async def _run_gemini_session(self, audio_input_queue, video_input_queue, text_input_queue, output_callback, interrupt_callback):
        try:
            start_time = asyncio.get_event_loop().time()
            async for event in self.gemini_client.start_session(
                audio_input_queue=audio_input_queue,
                video_input_queue=video_input_queue,
                text_input_queue=text_input_queue,
                audio_output_callback=output_callback,
                audio_interrupt_callback=interrupt_callback,
                manual_activity_detection=True,
                system_instruction=self.system_prompt,
                voice_name=self.voice_name,
            ):
                if event:
                    event_type = event.get("type", "unknown")
                    if event_type in ("user", "gemini"):
                        speaker = "user" if event_type == "user" else "agent"
                        text = event.get("text", "")
                        elapsed = asyncio.get_event_loop().time() - start_time
                        await self.save_transcript_segment(speaker, text, elapsed)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in Twilio Gemini Session wrapper: {e}")
