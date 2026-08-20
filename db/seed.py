import asyncio
import datetime
import os
import sys
from pathlib import Path

# Add project root to python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from db.engine import async_session, init_db
from db.models import Agent, PhoneNumber, CallLog, Transcript, Tool, UserSettings, Appointment


async def seed():
    await init_db()

    async with async_session() as session:
        existing = (await session.execute(
            Agent.__table__.select().limit(1)
        )).first()
        if existing:
            print("Database already seeded. Skipping.")
            return

        agent = Agent(
            name="Sarah Connor",
            system_prompt=(
                "You are Sarah, an AI receptionist for Bright Smile Dental Clinic. "
                "You handle appointment bookings, answer questions about services and pricing, "
                "and help patients with general inquiries. Be warm, professional, and concise. "
                "If a patient has a dental emergency, offer to transfer them to Dr. Williams immediately. "
                "If you cannot answer a question, search the knowledge base first. "
                "If you still cannot help, offer to transfer to a human staff member."
            ),
            voice_name="Charon",
            greeting="Hi there! Thanks for calling Bright Smile Dental. This is Sarah, how can I help you today?",
            language="en-US",
            tools_enabled=True,
            is_active=True,
        )
        session.add(agent)
        await session.flush()

        phone1 = PhoneNumber(
            number="+15553456789",
            friendly_name="Main Inbound Line",
            agent_id=agent.id,
            call_type="inbound",
            webhook_url="https://voxagent.ai/api/webhooks/twilio/inbound",
            is_active=True,
        )
        phone2 = PhoneNumber(
            number="+15559876543",
            friendly_name="Campaign Outbound Line",
            agent_id=agent.id,
            call_type="outbound",
            webhook_url="https://voxagent.ai/api/webhooks/twilio/inbound",
            is_active=True,
        )
        session.add_all([phone1, phone2])

        now = datetime.datetime.utcnow()
        calls = [
            CallLog(
                call_sid="CA_seed_001",
                phone_number="+15553456789",
                caller_number="+15551112222",
                agent_id=agent.id,
                direction="inbound",
                status="completed",
                duration=145,
                channel="twilio",
                created_at=now - datetime.timedelta(hours=2),
            ),
            CallLog(
                call_sid="CA_seed_002",
                phone_number="+15553456789",
                caller_number="+15553334444",
                agent_id=agent.id,
                direction="inbound",
                status="completed",
                duration=82,
                channel="twilio",
                created_at=now - datetime.timedelta(hours=5),
            ),
            CallLog(
                call_sid="CA_seed_003",
                phone_number="+15553456789",
                caller_number="+15555556666",
                agent_id=agent.id,
                direction="inbound",
                status="missed",
                duration=0,
                channel="twilio",
                created_at=now - datetime.timedelta(hours=8),
            ),
        ]
        session.add_all(calls)
        await session.flush()

        transcripts = [
            Transcript(call_id=calls[0].id, speaker="agent", text="Hi there! Thanks for calling Bright Smile Dental. This is Sarah, how can I help you today?", timestamp=0.0),
            Transcript(call_id=calls[0].id, speaker="user", text="Hi, I'd like to book a teeth cleaning appointment for next Tuesday.", timestamp=3.2),
            Transcript(call_id=calls[0].id, speaker="agent", text="I'd be happy to help with that! Let me check our availability for next Tuesday. What time works best for you — morning or afternoon?", timestamp=5.8),
            Transcript(call_id=calls[0].id, speaker="user", text="Morning please, around 10 AM if possible.", timestamp=10.1),
            Transcript(call_id=calls[0].id, speaker="agent", text="Let me check… Great news, we have a 10:15 AM slot available with Dr. Williams. Shall I book that for you?", timestamp=12.5),
            Transcript(call_id=calls[1].id, speaker="agent", text="Hi there! Thanks for calling Bright Smile Dental. This is Sarah, how can I help you today?", timestamp=0.0),
            Transcript(call_id=calls[1].id, speaker="user", text="How much does a root canal cost?", timestamp=2.4),
            Transcript(call_id=calls[1].id, speaker="agent", text="Root canal treatment at our clinic typically ranges from $700 to $1,200 depending on the tooth and complexity. We also offer payment plans. Would you like me to schedule a consultation?", timestamp=4.6),
        ]
        session.add_all(transcripts)

        tools = [
            Tool(name="check_availability", description="Check appointment slot availability for a given date and time", tool_type="function", is_enabled=True),
            Tool(name="book_appointment", description="Book an appointment for a patient", tool_type="function", is_enabled=True),
            Tool(name="lookup_customer", description="Look up customer records by phone number", tool_type="function", is_enabled=True),
            Tool(name="search_knowledge_base", description="Search uploaded documents for relevant information", tool_type="function", is_enabled=True),
            Tool(name="request_human_transfer", description="Transfer the caller to a human staff member", tool_type="function", is_enabled=True),
            Tool(name="send_confirmation_sms", description="Send an SMS confirmation to the caller", tool_type="function", is_enabled=True),
        ]
        session.add_all(tools)

        user_settings = UserSettings(
            name="Admin",
            email="admin@brightsmile.com",
            company="Bright Smile Dental Clinic",
            timezone="America/New_York",
        )
        session.add(user_settings)

        # Seed sample appointments
        import datetime as dt
        tomorrow = (dt.date.today() + dt.timedelta(days=1)).strftime("%Y-%m-%d")
        day_after = (dt.date.today() + dt.timedelta(days=2)).strftime("%Y-%m-%d")

        appointments = [
            Appointment(name="John Doe", phone="+15551112222", date=tomorrow, time="10:00", notes="Routine Cleaning"),
            Appointment(name="Jane Smith", phone="+15553334444", date=day_after, time="14:30", notes="Root Canal consultation"),
        ]
        session.add_all(appointments)

        await session.commit()
        print("Database seeded successfully with sample dental clinic data.")


if __name__ == "__main__":
    asyncio.run(seed())
