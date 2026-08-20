import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from config import settings
from db.engine import init_db
from api import agents, calls, campaigns, knowledge, phone_numbers, settings as api_settings, webhooks, appointments

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VoxAgent Core App",
    description="AI Phone Assistant and RAG Console API",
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


app.include_router(agents.router)
app.include_router(calls.router)
app.include_router(campaigns.router)
app.include_router(knowledge.router)
app.include_router(phone_numbers.router)
app.include_router(api_settings.router)
app.include_router(webhooks.router)
app.include_router(appointments.router)

app.mount("/static", StaticFiles(directory="frontend"), name="static")
app.mount("/static/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")


@app.get("/")
async def root():
    return FileResponse("frontend/index.html")


@app.get("/admin")
async def admin_root():
    return FileResponse("frontend/admin/index.html")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "voxagent-core"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
