import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory for the backend project
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env in backend dir, or fallback to root dir
env_path = BASE_DIR / ".env"
if not env_path.exists():
    env_path = BASE_DIR.parent / ".env"

load_dotenv(dotenv_path=env_path)

class Settings:
    MONGODB_URI: str = os.getenv("MONGODB_URI", "")
    MONGODB_DATABASE: str = os.getenv("MONGODB_DATABASE", "ai_lost_found")
    
    # Accept standard uppercase or fallback keys
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY") or os.getenv("OpenRouter_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL") or os.getenv("OpenRouter_Model", "google/gemini-2.5-flash")

settings = Settings()
