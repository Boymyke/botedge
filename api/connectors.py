from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.engine import get_session
from db.models import Connector

router = APIRouter(prefix="/api/connectors", tags=["Connectors"])


@router.get("")
async def list_connectors(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Connector))
    connectors = result.scalars().all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "category": c.category,
            "description": c.description,
            "icon": c.icon,
            "status": c.status,
        }
        for c in connectors
    ]


@router.post("/{connector_id}/toggle")
async def toggle_connector(connector_id: str, session: AsyncSession = Depends(get_session)):
    connector = await session.get(Connector, connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")

    if connector.status == "connected":
        connector.status = "not_connected"
        if connector_id == "whatsapp":
            from mcp.whatsapp_manager import manager
            await manager.stop()
    else:
        connector.status = "connected"
        if connector_id == "whatsapp":
            from mcp.whatsapp_manager import manager
            await manager.start()

    await session.commit()
    await session.refresh(connector)

    return {
        "id": connector.id,
        "name": connector.name,
        "status": connector.status,
    }


@router.get("/whatsapp/status")
async def get_whatsapp_status(session: AsyncSession = Depends(get_session)):
    from mcp.whatsapp_manager import manager
    connector = await session.get(Connector, "whatsapp")
    is_active = connector.status == "connected" if connector else False

    if not is_active:
        return {
            "enabled": False,
            "status": "disconnected",
            "qr_code": None,
            "profile": None
        }

    phone_number = ""
    if manager.status in ("connected", "sync_complete", "syncing"):
        try:
            import sqlite3
            db_path = manager.bridge_dir / "store" / "whatsapp.db"
            if db_path.exists():
                conn = sqlite3.connect(str(db_path))
                row = conn.execute("SELECT jid FROM device LIMIT 1").fetchone()
                if row:
                    phone_number = row[0].split(".")[0].split("@")[0]
                conn.close()
        except Exception:
            pass

    return {
        "enabled": True,
        "status": manager.status,
        "qr_code": manager.qr_code,
        "profile": {
            "name": "WhatsApp Account",
            "phone": phone_number or None
        } if manager.status in ("connected", "sync_complete", "syncing") else None
    }


@router.post("/whatsapp/logout")
async def logout_whatsapp():
    from mcp.whatsapp_manager import manager
    await manager.logout()
    return {"status": "success", "message": "Logged out successfully"}
