import asyncio
import logging
import datetime
from sqlalchemy import select
from twilio.rest import Client as TwilioClient

from db.engine import async_session
from db.models import Campaign, CampaignContact, PhoneNumber
from config import settings

logger = logging.getLogger(__name__)


class CampaignRunner:
    def __init__(self):
        self.active_tasks = {}

    async def run_campaign(self, campaign_id: int):
        async with async_session() as session:
            campaign = await session.get(Campaign, campaign_id)
            if not campaign or campaign.status != "active":
                return

            result = await session.execute(
                select(CampaignContact).where(
                    CampaignContact.campaign_id == campaign_id,
                    CampaignContact.status == "pending"
                )
            )
            contacts = result.scalars().all()

            result_phone = await session.execute(
                select(PhoneNumber).where(PhoneNumber.agent_id == campaign.agent_id, PhoneNumber.call_type == "outbound").limit(1)
            )
            phone = result_phone.scalar_one_or_none()
            from_number = phone.number if phone else settings.TWILIO_PHONE_NUMBER

        for contact in contacts:
            async with async_session() as session:
                camp = await session.get(Campaign, campaign_id)
                if not camp or camp.status != "active":
                    break

            logger.info(f"Dialing contact {contact.name} ({contact.phone}) for campaign {campaign_id}")

            call_sid = f"CA_out_{contact.id}"
            call_status = "answered"

            if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_APP_HOST:
                try:
                    client = TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                    twiml = f"""<Response>
    <Say>Connecting to Gemini Live.</Say>
    <Connect>
        <Stream url="wss://{settings.TWILIO_APP_HOST}/api/webhooks/twilio/stream">
            <Parameter name="phone_number" value="{from_number}" />
        </Stream>
    </Connect>
</Response>"""
                    call = client.calls.create(
                        to=contact.phone,
                        from_=from_number,
                        twiml=twiml
                    )
                    call_sid = call.sid
                    call_status = "queued"
                except Exception as e:
                    logger.error(f"Failed to place Twilio call: {e}")
                    call_status = "failed"

            async with async_session() as session:
                db_contact = await session.get(CampaignContact, contact.id)
                if db_contact:
                    db_contact.status = call_status
                    db_contact.call_sid = call_sid
                    db_contact.called_at = datetime.datetime.utcnow()

                db_campaign = await session.get(Campaign, campaign_id)
                if db_campaign:
                    db_campaign.dialed_contacts += 1
                    if call_status == "answered" or call_status == "queued":
                        db_campaign.answered_contacts += 1
                await session.commit()

            await asyncio.sleep(5)

        async with async_session() as session:
            db_campaign = await session.get(Campaign, campaign_id)
            if db_campaign and db_campaign.status == "active":
                db_campaign.status = "completed"
                await session.commit()

    def start_campaign_task(self, campaign_id: int):
        task = asyncio.create_task(self.run_campaign(campaign_id))
        self.active_tasks[campaign_id] = task

    def stop_campaign_task(self, campaign_id: int):
        if campaign_id in self.active_tasks:
            self.active_tasks[campaign_id].cancel()
            del self.active_tasks[campaign_id]
