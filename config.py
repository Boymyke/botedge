import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    MODEL: str = "gemini-3.1-flash-live-preview"

    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_APP_HOST: str = ""
    TWILIO_PHONE_NUMBER: str = ""

    DATABASE_URL: str = "sqlite+aiosqlite:///data/voxagent.db"
    UPLOAD_DIR: str = "uploads"

    MCP_ENABLED: bool = True

    GMAIL_EMAIL: str = ""
    GMAIL_PASSWORD: str = ""

    BASE_DIR: Path = Path(__file__).resolve().parent

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def upload_path(self) -> Path:
        path = self.BASE_DIR / self.UPLOAD_DIR
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def data_path(self) -> Path:
        path = self.BASE_DIR / "data"
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
