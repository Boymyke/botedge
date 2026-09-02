import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from db.engine import async_session, init_db
from db.models import Conversation, Message, Connector, UserSettings


async def seed():
    await init_db()

    async with async_session() as session:
        existing_connectors = (await session.execute(
            Connector.__table__.select().limit(1)
        )).first()

        if not existing_connectors:
            connectors = [
                Connector(
                    id="memory",
                    name="Memory MCP",
                    category="System",
                    description="Persistent context across sessions.",
                    icon="Brain",
                    status="not_connected"
                ),
                Connector(
                    id="websearch",
                    name="Web Search",
                    category="Web",
                    description="Live info lookup.",
                    icon="Globe",
                    status="not_connected"
                ),
                Connector(
                    id="gmail",
                    name="Gmail MCP",
                    category="Communication",
                    description="Inbox read/draft.",
                    icon="Mail",
                    status="not_connected"
                ),
                Connector(
                    id="filesystem",
                    name="Filesystem MCP",
                    category="System",
                    description="Local file read/write.",
                    icon="HardDrive",
                    status="not_connected"
                ),
                Connector(
                    id="maps",
                    name="Google Maps MCP",
                    category="Web",
                    description="Directions, nearby places.",
                    icon="Map",
                    status="not_connected"
                ),
                Connector(
                    id="slack",
                    name="Slack MCP",
                    category="Communication",
                    description="Channel messages, threads, posting.",
                    icon="Slack",
                    status="not_connected"
                ),
                Connector(
                    id="whatsapp",
                    name="WhatsApp MCP",
                    category="Communication",
                    description="Send/read messages (community server, less stable).",
                    icon="MessageCircle",
                    status="not_connected"
                ),
                Connector(
                    id="pdf",
                    name="PDF MCP",
                    category="Utility",
                    description="Read/extract/generate PDFs.",
                    icon="FileText",
                    status="not_connected"
                ),
                Connector(
                    id="computeruse",
                    name="Computer Use MCP",
                    category="System",
                    description="Lets the assistant control your screen (mouse, keyboard, clicks, opening apps) to perform actions on your machine by voice.",
                    icon="Monitor",
                    status="not_connected"
                )
            ]
            session.add_all(connectors)

        existing_user = (await session.execute(
            UserSettings.__table__.select().limit(1)
        )).first()

        if not existing_user:
            user = UserSettings(
                name="Admin User",
                email="admin@botedge.ai",
                company="BOTEDGE Inc.",
                timezone="UTC"
            )
            session.add(user)

        existing_convs = (await session.execute(
            Conversation.__table__.select().limit(1)
        )).first()

        if not existing_convs:
            convs = [
                Conversation(
                    id="c1",
                    title="Landing page structure",
                    preview="Plan the hierarchy for a conversion page"
                ),
                Conversation(
                    id="c2",
                    title="Product launch ideas",
                    preview="Generate launch angles for a SaaS product"
                ),
                Conversation(
                    id="c3",
                    title="Rewrite project summary",
                    preview="Make this product summary more concise"
                )
            ]
            session.add_all(convs)
            await session.flush()

            messages = [
                Message(
                    id="m1",
                    conversation_id="c1",
                    role="user",
                    content="Help me structure a conversion-focused landing page for a new AI product.",
                    attachments_json="[]",
                    pasted_texts_json="[]"
                ),
                Message(
                    id="m2",
                    conversation_id="c1",
                    role="assistant",
                    content="Start with a sharp value proposition, then build trust with proof, explain the workflow, show the strongest use cases, remove objections, and finish with one clear call to action.",
                    attachments_json="[]",
                    pasted_texts_json="[]"
                ),
                Message(
                    id="m3",
                    conversation_id="c2",
                    role="user",
                    content="Give me three launch angles for an AI SaaS product.",
                    attachments_json="[]",
                    pasted_texts_json="[]"
                )
            ]
            session.add_all(messages)

        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
