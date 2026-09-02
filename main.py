import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import settings
from db.engine import init_db
from api import conversations, messages, uploads, connectors, chat, voice, settings as api_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BOTEDGE Core App",
    description="AI Agent Workspace and MCP Console API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database tables initialized.")

    import os
    import sys
    import subprocess
    from pathlib import Path

    backend_dir = Path(__file__).resolve().parent
    bridge_dir = backend_dir / "whatsapp-bridge"
    binary_name = "whatsapp-bridge.exe" if sys.platform == "win32" else "whatsapp-bridge"
    binary_path = bridge_dir / binary_name

    if not binary_path.exists():
        go_installed = False
        try:
            subprocess.run(["go", "version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            go_installed = True
        except Exception:
            pass

        if go_installed:
            logger.info("WhatsApp bridge binary missing. Compiling from source...")
            try:
                subprocess.run(["go", "build", "-o", binary_name], cwd=str(bridge_dir), check=True)
                logger.info("WhatsApp bridge compiled successfully.")
            except Exception as e:
                logger.error(f"Failed to compile WhatsApp bridge: {str(e)}")
        else:
            logger.info("Go compiler not found. Attempting to download precompiled binary...")
            try:
                import urllib.request
                import platform as pf
                
                if sys.platform == "win32":
                    asset_suffix = "windows-amd64.exe"
                elif sys.platform == "darwin":
                    arch = "arm64" if pf.machine() == "arm64" else "amd64"
                    asset_suffix = f"darwin-{arch}"
                else:
                    arch = "arm64" if pf.machine() == "arm64" else "amd64"
                    asset_suffix = f"linux-{arch}"

                repo_url = "https://github.com/Boymyke/botedge"
                version = "0.6.0"
                download_url = f"{repo_url}/releases/download/v{version}/whatsapp-bridge-{asset_suffix}"
                
                logger.info(f"Downloading precompiled binary from {download_url}...")
                urllib.request.urlretrieve(download_url, str(binary_path))
                
                if sys.platform != "win32":
                    os.chmod(str(binary_path), 0o755)
                logger.info("WhatsApp bridge binary downloaded and configured successfully.")
            except Exception as e:
                logger.error(f"Failed to download precompiled binary: {str(e)}")
    else:
        logger.info("WhatsApp bridge binary exists. Skipping build.")

    try:
        from db.models import Connector
        from db.engine import async_session
        from mcp.whatsapp_manager import manager
        async with async_session() as session:
            connector = await session.get(Connector, "whatsapp")
            is_active = connector.status == "connected" if connector else False
        if is_active:
            await manager.start()
            logger.info("WhatsApp bridge manager started successfully.")
        else:
            logger.info("WhatsApp connector is disabled. Skipping background process startup.")
    except Exception as e:
        logger.error(f"Failed to check or start WhatsApp bridge manager: {str(e)}")


@app.on_event("shutdown")
async def on_shutdown():
    try:
        from mcp.whatsapp_manager import manager
        await manager.stop()
        logger.info("WhatsApp bridge manager stopped successfully.")
    except Exception as e:
        logger.error(f"Failed to stop WhatsApp bridge manager: {str(e)}")


app.include_router(conversations.router)
app.include_router(messages.router)
app.include_router(uploads.router)
app.include_router(connectors.router)
app.include_router(chat.router)
app.include_router(voice.router)
app.include_router(api_settings.router)

app.mount("/static/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "botedge-core"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
