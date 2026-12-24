"""Database and AI client, created once and imported everywhere."""
from pymongo import MongoClient
from google import genai
import config

import certifi
client = MongoClient(config.MONGO_URI, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=15000)
db = client[config.DB_NAME]

users = db["users"]
resumes = db["resumes"]
history = db["history"]
jobs = db["jobs"]
aptitude_qs = db["aptitude_questions"]
coding_problems = db["coding_problems"]
coding_submissions = db["coding_submissions"]
mock_sessions = db["mock_sessions"]
ai_calls = db["ai_calls"]

# every collection that holds one student's private data (used when deleting an account)
USER_DATA = [resumes, history, coding_submissions, mock_sessions, ai_calls]

ai = genai.Client(api_key=config.GEMINI_API_KEY) if config.GEMINI_API_KEY else None


def ensure_indexes():
    try:
        users.create_index("email", unique=True)
        history.create_index([("user_id", 1), ("created_at", -1)])
        resumes.create_index("user_id", unique=True)
        ai_calls.create_index("at", expireAfterSeconds=3600)   # old rate-limit records clean themselves
    except Exception as e:                                       # never stop the app for an index problem
        print("Index warning:", e)

        