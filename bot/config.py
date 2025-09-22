import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str
    DATABASE_URL: str = "sqlite+aiosqlite:///./data.db"
    ADMIN_IDS: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
