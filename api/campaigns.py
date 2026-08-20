import csv
import io
import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional

from db.engine import get_session
from db.models import Campaign, CampaignContact
from config import settings

router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


@router.get("")
async def list_campaigns(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Campaign).order_by(Campaign.created_at.desc())
    )
    campaigns = result.scalars().all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "agent_id": c.agent_id,
            "status": c.status,
            "total_contacts": c.total_contacts,
            "dialed_contacts": c.dialed_contacts,
            "answered_contacts": c.answered_contacts,
            "progress": round((c.dialed_contacts / c.total_contacts * 100) if c.total_contacts > 0 else 0),
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "launched_at": c.launched_at.isoformat() if c.launched_at else None,
        }
        for c in campaigns
    ]


@router.post("", status_code=201)
async def create_campaign(
    name: str = Form(...),
    agent_id: int = Form(...),
    csv_file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
):
    content = await csv_file.read()
    text = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))

    contacts = []
    for row in reader:
        name_field = row.get("Name", row.get("name", ""))
        phone_field = row.get("Phone", row.get("phone", ""))
        custom1 = row.get("CustomField1", row.get("custom_field_1", ""))
        custom2 = row.get("CustomField2", row.get("custom_field_2", ""))

        if phone_field:
            contacts.append({
                "name": name_field,
                "phone": phone_field,
                "custom_field_1": custom1,
                "custom_field_2": custom2,
            })

    csv_filename = f"campaign_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    save_path = settings.upload_path / csv_filename
    save_path.write_bytes(content)

    campaign = Campaign(
        name=name,
        agent_id=agent_id,
        status="draft",
        total_contacts=len(contacts),
        csv_filename=csv_filename,
    )
    session.add(campaign)
    await session.flush()

    for c in contacts:
        session.add(CampaignContact(
            campaign_id=campaign.id,
            name=c["name"],
            phone=c["phone"],
            custom_field_1=c["custom_field_1"],
            custom_field_2=c["custom_field_2"],
        ))

    await session.commit()
    await session.refresh(campaign)
    return {
        "id": campaign.id,
        "name": campaign.name,
        "total_contacts": campaign.total_contacts,
        "status": campaign.status,
    }


@router.post("/{campaign_id}/launch")
async def launch_campaign(campaign_id: int, session: AsyncSession = Depends(get_session)):
    campaign = await session.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    if campaign.status == "active":
        raise HTTPException(status_code=400, detail="Campaign is already running")

    campaign.status = "active"
    campaign.launched_at = datetime.datetime.utcnow()
    await session.commit()

    return {"id": campaign.id, "status": "active", "message": "Campaign launched. Dialing will begin shortly."}


@router.post("/{campaign_id}/stop")
async def stop_campaign(campaign_id: int, session: AsyncSession = Depends(get_session)):
    campaign = await session.get(Campaign, campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    campaign.status = "paused"
    await session.commit()
    return {"id": campaign.id, "status": "paused"}


@router.get("/{campaign_id}/analytics")
async def campaign_analytics(campaign_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Campaign).options(selectinload(Campaign.contacts)).where(Campaign.id == campaign_id)
    )
    campaign = result.scalar_one_or_none()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    status_counts = {}
    for contact in campaign.contacts:
        status_counts[contact.status] = status_counts.get(contact.status, 0) + 1

    return {
        "id": campaign.id,
        "name": campaign.name,
        "total_contacts": campaign.total_contacts,
        "dialed_contacts": campaign.dialed_contacts,
        "answered_contacts": campaign.answered_contacts,
        "progress": round((campaign.dialed_contacts / campaign.total_contacts * 100) if campaign.total_contacts > 0 else 0),
        "status_breakdown": status_counts,
    }
