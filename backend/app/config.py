import os
from pathlib import Path
from dotenv import load_dotenv

# Locate .env file relative to project root or backend folder
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings:
    MONGODB_URI: str = os.getenv("MONGODB_URI", "").strip().strip('"').strip("'")
    MONGODB_DATABASE: str = os.getenv("MONGODB_DATABASE", "ai_lost_found").strip()
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "").strip().strip('"').strip("'")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash").strip()

settings = Settings()
