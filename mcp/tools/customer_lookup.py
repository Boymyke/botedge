from sqlalchemy import select
from db.engine import async_session
from db.models import Appointment, CampaignContact

async def lookup_customer(phone: str) -> str:
    cleaned_phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")

    async with async_session() as session:
        result_app = await session.execute(
            select(Appointment).where(
                Appointment.phone.contains(cleaned_phone)
            )
        )
        appointment = result_app.scalars().first()
        if appointment:
            return f"Found patient record: {appointment.name} who has a booked slot on {appointment.date} at {appointment.time} ({appointment.notes})."

        result_contact = await session.execute(
            select(CampaignContact).where(
                CampaignContact.phone.contains(cleaned_phone)
            )
        )
        contact = result_contact.scalars().first()
        if contact:
            return f"Found contact record in outbound campaigns list: {contact.name} (Phone: {contact.phone}, Status: {contact.status})."

        return f"No patient records found in database for the phone number: {phone}."
