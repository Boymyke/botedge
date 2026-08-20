import datetime
from sqlalchemy import select
from twilio.rest import Client as TwilioClient

from db.engine import async_session
from db.models import Approval
from config import settings


class HumanEscalation:
    def __init__(self):
        pass

    async def request_transfer(self, call_sid: str, reason: str, transfer_to: str = "+15550000000"):
        async with async_session() as session:
            approval = Approval(
                call_sid=call_sid,
                action_type="transfer",
                reason=reason,
                transfer_to=transfer_to,
                status="pending"
            )
            session.add(approval)
            await session.commit()
            return approval.id

    async def check_approval_status(self, approval_id: int) -> str:
        async with async_session() as session:
            approval = await session.get(Approval, approval_id)
            return approval.status if approval else "not_found"

    async def execute_transfer(self, approval_id: int):
        async with async_session() as session:
            approval = await session.get(Approval, approval_id)
            if not approval or approval.status != "approved":
                return False

            approval.resolved_at = datetime.datetime.utcnow()
            await session.commit()

            if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
                try:
                    client = TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                    twiml = f"""<Response>
    <Say>Connecting you to a human representative now. Please hold.</Say>
    <Dial>{approval.transfer_to}</Dial>
</Response>"""
                    client.calls(approval.call_sid).update(twiml=twiml)
                    return True
                except Exception:
                    pass
            return False
