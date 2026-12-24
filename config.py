"""Reads settings from the .env file (locally) or from environment variables (on Render)."""
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "")
MONGO_URI = os.getenv("MONGO_URI", "")
DB_NAME = os.getenv("DB_NAME", "careerpilot")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
FRONTEND_URL = [u.strip().rstrip("/") for u in
                os.getenv("FRONTEND_URL", "http://127.0.0.1:5500,http://localhost:5500").split(",") if u.strip()]
AI_CALLS_PER_HOUR = int(os.getenv("AI_CALLS_PER_HOUR", "40"))   # protects your AI quota
MAX_UPLOAD_MB = 5

if len(SECRET_KEY) < 16:
    raise RuntimeError("SECRET_KEY is missing or too short. Put a random 32+ character value in .env")
if not MONGO_URI:
    raise RuntimeError("MONGO_URI is missing. Add your MongoDB Atlas connection string to .env")