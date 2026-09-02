import datetime
from typing import List, Dict, Any
from sqlalchemy import select

from db.engine import async_session
from db.models import MemoryItem, ContextArchive, ConversationSummary


async def save_memories(key: str, value: str) -> str:
    async with async_session() as session:
        result = await session.execute(select(MemoryItem).where(MemoryItem.key == key))
        memory = result.scalar_one_or_none()

        if memory:
            memory.value = value
            memory.updated_at = datetime.datetime.utcnow()
        else:
            memory = MemoryItem(key=key, value=value)
            session.add(memory)

        await session.commit()
        return f"Successfully saved memory key '{key}' with value '{value}'."


async def get_memories() -> List[Dict[str, str]]:
    async with async_session() as session:
        result = await session.execute(select(MemoryItem))
        memories = result.scalars().all()
        return [
            {
                "key": m.key,
                "value": m.value,
                "created_at": m.created_at.isoformat() if m.created_at else None,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None
            }
            for m in memories
        ]


async def add_memories(key: str, value: str) -> str:
    async with async_session() as session:
        result = await session.execute(select(MemoryItem).where(MemoryItem.key == key))
        memory = result.scalar_one_or_none()

        if memory:
            memory.value = f"{memory.value}\n{value}"
            memory.updated_at = datetime.datetime.utcnow()
            action = "Appended to"
        else:
            memory = MemoryItem(key=key, value=value)
            session.add(memory)
            action = "Created"

        await session.commit()
        return f"Successfully {action.lower()} memory key '{key}'."


async def clear_memories() -> str:
    async with async_session() as session:
        await session.execute(MemoryItem.__table__.delete())
        await session.commit()
        return "Successfully cleared all stored memories."


async def archive_context(content: str, tags: List[str]) -> str:
    async with async_session() as session:
        tags_csv = ",".join([t.strip().lower() for t in tags])
        archive = ContextArchive(content=content, tags_csv=tags_csv)
        session.add(archive)
        await session.commit()
        return f"Successfully archived context with tags: {tags}."


async def retrieve_context() -> List[Dict[str, Any]]:
    async with async_session() as session:
        result = await session.execute(select(ContextArchive))
        archives = result.scalars().all()
        return [
            {
                "id": a.id,
                "content": a.content,
                "tags": [t.strip() for t in a.tags_csv.split(",") if t.strip()] if a.tags_csv else [],
                "created_at": a.created_at.isoformat() if a.created_at else None
            }
            for a in archives
        ]


async def score_relevance(query: str) -> List[Dict[str, Any]]:
    async with async_session() as session:
        result = await session.execute(select(ContextArchive))
        archives = result.scalars().all()

        query_terms = [t.lower() for t in query.split() if len(t) > 2]
        scored = []

        for a in archives:
            content_lower = a.content.lower()
            score = 0
            for term in query_terms:
                score += content_lower.count(term)

            tags = [t.strip() for t in a.tags_csv.split(",") if t.strip()] if a.tags_csv else []
            for tag in tags:
                if tag in query_terms:
                    score += 5

            if score > 0 or not query_terms:
                scored.append({
                    "id": a.id,
                    "content": a.content,
                    "tags": tags,
                    "score": score,
                    "created_at": a.created_at.isoformat() if a.created_at else None
                })

        scored = sorted(scored, key=lambda x: x["score"], reverse=True)
        return scored


async def create_summary(conversation_id: str, summary: str) -> str:
    async with async_session() as session:
        conv_summary = ConversationSummary(conversation_id=conversation_id, summary=summary)
        session.add(conv_summary)
        await session.commit()
        return f"Successfully created summary for conversation '{conversation_id}'."


async def get_conversation_summaries(conversation_id: str) -> List[Dict[str, Any]]:
    async with async_session() as session:
        result = await session.execute(
            select(ConversationSummary)
            .where(ConversationSummary.conversation_id == conversation_id)
            .order_by(ConversationSummary.created_at.desc())
        )
        summaries = result.scalars().all()
        return [
            {
                "id": s.id,
                "conversation_id": s.conversation_id,
                "summary": s.summary,
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
            for s in summaries
        ]


async def search_context_by_tags(tags: List[str]) -> List[Dict[str, Any]]:
    async with async_session() as session:
        result = await session.execute(select(ContextArchive))
        archives = result.scalars().all()

        search_tags = [t.strip().lower() for t in tags]
        matches = []

        for a in archives:
            archive_tags = [t.strip().lower() for t in a.tags_csv.split(",") if t.strip()] if a.tags_csv else []
            if any(t in archive_tags for t in search_tags):
                matches.append({
                    "id": a.id,
                    "content": a.content,
                    "tags": archive_tags,
                    "created_at": a.created_at.isoformat() if a.created_at else None
                })

        return matches
