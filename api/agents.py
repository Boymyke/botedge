from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from db.engine import get_session
from db.models import Agent

router = APIRouter(prefix="/api/agents", tags=["Agents"])


AVAILABLE_VOICES = [
    {"id": "Charon", "name": "Charon", "gender": "Male", "style": "Calm, professional"},
    {"id": "Kore", "name": "Kore", "gender": "Female", "style": "Friendly, warm"},
    {"id": "Fenrir", "name": "Fenrir", "gender": "Male", "style": "Deep, authoritative"},
    {"id": "Aoede", "name": "Aoede", "gender": "Female", "style": "Gentle, soothing"},
    {"id": "Puck", "name": "Puck", "gender": "Male", "style": "Energetic, upbeat"},
    {"id": "Leda", "name": "Leda", "gender": "Female", "style": "Clear, articulate"},
]


class AgentCreate(BaseModel):
    name: str
    system_prompt: str = "You are a helpful AI phone assistant."
    voice_name: str = "Charon"
    greeting: str = "Hello! How can I help you today?"
    language: str = "en-US"
    tools_enabled: bool = True


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    system_prompt: Optional[str] = None
    voice_name: Optional[str] = None
    greeting: Optional[str] = None
    language: Optional[str] = None
    tools_enabled: Optional[bool] = None
    is_active: Optional[bool] = None


@router.get("/voices")
async def list_voices():
    return AVAILABLE_VOICES


@router.get("")
async def list_agents(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Agent).order_by(Agent.created_at.desc()))
    agents = result.scalars().all()
    return [
        {
            "id": a.id,
            "name": a.name,
            "system_prompt": a.system_prompt,
            "voice_name": a.voice_name,
            "greeting": a.greeting,
            "language": a.language,
            "tools_enabled": a.tools_enabled,
            "is_active": a.is_active,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in agents
    ]


@router.get("/{agent_id}")
async def get_agent(agent_id: int, session: AsyncSession = Depends(get_session)):
    agent = await session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {
        "id": agent.id,
        "name": agent.name,
        "system_prompt": agent.system_prompt,
        "voice_name": agent.voice_name,
        "greeting": agent.greeting,
        "language": agent.language,
        "tools_enabled": agent.tools_enabled,
        "is_active": agent.is_active,
        "created_at": agent.created_at.isoformat() if agent.created_at else None,
        "updated_at": agent.updated_at.isoformat() if agent.updated_at else None,
    }


@router.post("", status_code=201)
async def create_agent(data: AgentCreate, session: AsyncSession = Depends(get_session)):
    agent = Agent(
        name=data.name,
        system_prompt=data.system_prompt,
        voice_name=data.voice_name,
        greeting=data.greeting,
        language=data.language,
        tools_enabled=data.tools_enabled,
    )
    session.add(agent)
    await session.commit()
    await session.refresh(agent)
    return {"id": agent.id, "name": agent.name, "created_at": agent.created_at.isoformat()}


@router.put("/{agent_id}")
async def update_agent(agent_id: int, data: AgentUpdate, session: AsyncSession = Depends(get_session)):
    agent = await session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(agent, key, value)

    await session.commit()
    await session.refresh(agent)
    return {"id": agent.id, "name": agent.name, "updated": True}


@router.delete("/{agent_id}")
async def delete_agent(agent_id: int, session: AsyncSession = Depends(get_session)):
    agent = await session.get(Agent, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    await session.delete(agent)
    await session.commit()
    return {"deleted": True}
