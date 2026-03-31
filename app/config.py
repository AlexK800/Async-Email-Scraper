import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@db:5432/scraper_db")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
LOG_FILE = os.getenv("LOG_FILE", "logs/scraper.log")
