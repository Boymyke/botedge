from sqlalchemy import select
from db.engine import async_session
from db.models import Appointment

async def check_availability(date: str, time: str) -> str:
    async with async_session() as session:
        result = await session.execute(
            select(Appointment).where(
                Appointment.date == date,
                Appointment.time == time
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return f"No, slot {time} on {date} is already booked. Please suggest another time."
        return f"Yes, slot {time} on {date} is currently available for booking."


async def book_appointment(name: str, phone: str, date: str, time: str) -> str:
    async with async_session() as session:
        result = await session.execute(
            select(Appointment).where(
                Appointment.date == date,
                Appointment.time == time
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return f"Failed: Slot {time} on {date} is already booked."

        appointment = Appointment(
            name=name,
            phone=phone,
            date=date,
            time=time,
            notes="Booked by AI Phone Assistant"
        )
        session.add(appointment)
        await session.commit()
        return f"Success: Appointment has been successfully booked in the database for {name} on {date} at {time}."
