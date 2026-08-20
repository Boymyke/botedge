from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from db.engine import get_session
from db.models import PhoneNumber, Agent

router = APIRouter(prefix="/api/numbers", tags=["Phone Numbers"])


class NumberPurchase(BaseModel):
    area_code: str
    agent_id: int
    friendly_name: Optional[str] = ""


class NumberUpdate(BaseModel):
    agent_id: Optional[int] = None
    friendly_name: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_numbers(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PhoneNumber).order_by(PhoneNumber.created_at.desc()))
    numbers = result.scalars().all()
    return [
        {
            "id": n.id,
            "number": n.number,
            "friendly_name": n.friendly_name,
            "agent_id": n.agent_id,
            "call_type": n.call_type,
            "webhook_url": n.webhook_url,
            "is_active": n.is_active,
            "sid": n.sid,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in numbers
    ]


@router.post("/search")
async def search_numbers(area_code: str):
    return [
        {"phone": f"+1 ({area_code}) 555-0192", "cost": "$1.15/mo", "location": "USA"},
        {"phone": f"+1 ({area_code}) 555-0431", "cost": "$1.15/mo", "location": "USA"},
        {"phone": f"+1 ({area_code}) 555-0812", "cost": "$1.15/mo", "location": "USA"},
    ]


@router.post("/buy")
async def buy_number(data: NumberPurchase, session: AsyncSession = Depends(get_session)):
    agent = await session.get(Agent, data.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    import random
    suffix = random.randint(1000, 9999)
    phone_str = f"+1 ({data.area_code}) 555-{suffix}"

    phone = PhoneNumber(
        number=phone_str,
        friendly_name=data.friendly_name or f"Virtual Line {suffix}",
        agent_id=data.agent_id,
        call_type="inbound",
        webhook_url="https://voxagent.ai/api/webhooks/twilio/inbound",
        is_active=True,
        sid=f"PN{random.randint(100000, 999999)}"
    )
    session.add(phone)
    await session.commit()
    await session.refresh(phone)

    return {
        "id": phone.id,
        "number": phone.number,
        "friendly_name": phone.friendly_name,
        "agent_id": phone.agent_id,
        "status": "active"
    }


@router.put("/{number_id}")
async def update_number(number_id: int, data: NumberUpdate, session: AsyncSession = Depends(get_session)):
    phone = await session.get(PhoneNumber, number_id)
    if not phone:
        raise HTTPException(status_code=404, detail="Phone number not found")

    if data.agent_id is not None:
        agent = await session.get(Agent, data.agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")
        phone.agent_id = data.agent_id

    if data.friendly_name is not None:
        phone.friendly_name = data.friendly_name
    if data.is_active is not None:
        phone.is_active = data.is_active

    await session.commit()
    await session.refresh(phone)
    return {"id": phone.id, "number": phone.number, "updated": True}


@router.delete("/{number_id}")
async def delete_number(number_id: int, session: AsyncSession = Depends(get_session)):
    phone = await session.get(PhoneNumber, number_id)
    if not phone:
        raise HTTPException(status_code=404, detail="Phone number not found")

    await session.delete(phone)
    await session.commit()
    return {"deleted": True}
