from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional

from db.engine import get_session
from db.models import CallLog, Transcript

router = APIRouter(prefix="/api/calls", tags=["Call Logs"])


@router.get("/stats")
async def call_stats(session: AsyncSession = Depends(get_session)):
    total = (await session.execute(select(func.count(CallLog.id)))).scalar() or 0
    completed = (await session.execute(
        select(func.count(CallLog.id)).where(CallLog.status == "completed")
    )).scalar() or 0
    missed = (await session.execute(
        select(func.count(CallLog.id)).where(CallLog.status == "missed")
    )).scalar() or 0
    avg_duration = (await session.execute(
        select(func.avg(CallLog.duration)).where(CallLog.status == "completed")
    )).scalar() or 0

    return {
        "total": total,
        "completed": completed,
        "missed": missed,
        "avg_duration": round(avg_duration, 1),
    }


@router.get("")
async def list_calls(
    status: Optional[str] = None,
    direction: Optional[str] = None,
    agent_id: Optional[int] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    query = select(CallLog).order_by(CallLog.created_at.desc())

    if status:
        query = query.where(CallLog.status == status)
    if direction:
        query = query.where(CallLog.direction == direction)
    if agent_id:
        query = query.where(CallLog.agent_id == agent_id)

    query = query.limit(limit).offset(offset)
    result = await session.execute(query)
    calls = result.scalars().all()

    return [
        {
            "id": c.id,
            "call_sid": c.call_sid,
            "phone_number": c.phone_number,
            "caller_number": c.caller_number,
            "agent_id": c.agent_id,
            "direction": c.direction,
            "status": c.status,
            "duration": c.duration,
            "channel": c.channel,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in calls
    ]


@router.get("/{call_id}")
async def get_call(call_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(CallLog).options(selectinload(CallLog.transcripts)).where(CallLog.id == call_id)
    )
    call = result.scalar_one_or_none()
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")

    return {
        "id": call.id,
        "call_sid": call.call_sid,
        "phone_number": call.phone_number,
        "caller_number": call.caller_number,
        "agent_id": call.agent_id,
        "direction": call.direction,
        "status": call.status,
        "duration": call.duration,
        "channel": call.channel,
        "recording_url": call.recording_url,
        "created_at": call.created_at.isoformat() if call.created_at else None,
        "transcripts": [
            {
                "id": t.id,
                "speaker": t.speaker,
                "text": t.text,
                "timestamp": t.timestamp,
            }
            for t in sorted(call.transcripts, key=lambda x: x.timestamp)
        ],
    }


@router.get("/{call_id}/transcript")
async def get_transcript(call_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Transcript).where(Transcript.call_id == call_id).order_by(Transcript.timestamp)
    )
    transcripts = result.scalars().all()
    if not transcripts:
        raise HTTPException(status_code=404, detail="No transcript found for this call")

    return [
        {
            "id": t.id,
            "speaker": t.speaker,
            "text": t.text,
            "timestamp": t.timestamp,
        }
        for t in transcripts
    ]
