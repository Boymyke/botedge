from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.engine import get_session
from db.models import Appointment

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


@router.get("")
async def list_appointments(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Appointment).order_by(Appointment.date.desc(), Appointment.time.desc())
    )
    appointments = result.scalars().all()
    return [
        {
            "id": a.id,
            "name": a.name,
            "phone": a.phone,
            "date": a.date,
            "time": a.time,
            "notes": a.notes,
            "created_at": a.created_at.isoformat() if a.created_at else None
        }
        for a in appointments
    ]


@router.delete("/{app_id}")
async def delete_appointment(app_id: int, session: AsyncSession = Depends(get_session)):
    app = await session.get(Appointment, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Appointment not found")
    await session.delete(app)
    await session.commit()
    return {"deleted": True}
