"""Helpers shared by all routes: login checks, PDF reading, AI calls, data cleaning."""
import re
import json
import datetime
from functools import wraps

import jwt
from bson import ObjectId
from bson.errors import InvalidId
from flask import request
from pypdf import PdfReader

import config
from extensions import users, history, ai, ai_calls, USER_DATA


def now():
    """Current UTC time (naive, to match what MongoDB returns)."""
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class ApiError(Exception):
    """Raise this anywhere to send a clean JSON error to the frontend."""
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message, self.status = message, status


def oid(value):
    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        raise ApiError("Invalid id", 400)


# ---------------- login / roles ----------------
def make_token(user):
    payload = {"user_id": str(user["_id"]), "exp": now() + datetime.timedelta(days=7)}
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            raise ApiError("Please login first", 401)
        try:
            data = jwt.decode(header[7:], config.SECRET_KEY, algorithms=["HS256"])
        except jwt.PyJWTError:
            raise ApiError("Session expired. Please login again", 401)
        user = users.find_one({"_id": oid(data.get("user_id"))})
        if not user:
            raise ApiError("Account not found", 401)
        request.user = user           # the role is read from the database, never from the token
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @token_required
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.user.get("role") != "admin":
            raise ApiError("Administrators only", 403)
        return f(*args, **kwargs)
    return wrapper


def uid():
    return str(request.user["_id"])


def public_user(user):
    return {"id": str(user["_id"]), "name": user["name"], "email": user["email"],
            "role": user.get("role", "student"), "profile": user.get("profile", {})}


def delete_user_data(user_id):
    """Removes a student's account and everything stored about them."""
    for col in USER_DATA:
        col.delete_many({"user_id": str(user_id)})
    users.delete_one({"_id": ObjectId(str(user_id))})


# ---------------- clean AI output ----------------
def num(v, lo=0, hi=100, default=0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return int(max(lo, min(hi, round(v))))


def text(v, limit=500):
    return str(v if v is not None else "").strip()[:limit]


def str_list(v, limit=10, each=300):
    return [text(i, each) for i in v if str(i).strip()][:limit] if isinstance(v, list) else []


def one_of(v, allowed, default):
    return v if v in allowed else default


# ---------------- resume PDF ----------------
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)\+?\d[\d\s().-]{8,}\d")


def redact(s):
    """Removes emails and phone numbers so they are never sent to the AI or stored."""
    s = EMAIL.sub("[email]", s)
    return PHONE.sub(lambda m: "[phone]" if sum(c.isdigit() for c in m.group()) >= 10 else m.group(), s)


def read_resume_pdf(file):
    if not file or not file.filename:
        raise ApiError("Please choose a PDF file")
    if not file.filename.lower().endswith(".pdf"):
        raise ApiError("Only PDF files are allowed")
    head = file.read(5)
    file.seek(0)
    if head != b"%PDF-":
        raise ApiError("This file is not a valid PDF")
    try:
        reader = PdfReader(file)
        if reader.is_encrypted:
            raise ApiError("Password-protected PDFs are not supported")
        if len(reader.pages) > 6:
            raise ApiError("A resume should be 6 pages or fewer")
        content = "\n".join((p.extract_text() or "") for p in reader.pages).strip()
    except ApiError:
        raise
    except Exception:
        raise ApiError("Could not read this PDF")
    if len(content) < 100:
        raise ApiError("No readable text found. Scanned or image-only PDFs are not supported")
    return content


# ---------------- AI ----------------
def check_ai_quota():
    since = now() - datetime.timedelta(hours=1)
    used = ai_calls.count_documents({"user_id": uid(), "at": {"$gte": since}})
    if used >= config.AI_CALLS_PER_HOUR:
        raise ApiError("You reached the hourly AI limit. Please try again later.", 429)
    ai_calls.insert_one({"user_id": uid(), "at": now()})


def ask_ai(prompt):
    """Sends a prompt to Gemini and returns the reply as a Python dict."""
    if ai is None:
        raise ApiError("AI is not configured on the server", 503)
    check_ai_quota()
    for _ in range(2):                       # one retry if the AI returns broken JSON
        try:
            res = ai.models.generate_content(
                model=config.GEMINI_MODEL, contents=prompt,
                config={"response_mime_type": "application/json"})
            data = json.loads(res.text)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            continue
        except Exception as e:
            print("AI error:", repr(e))
            raise ApiError("The AI service is busy or misconfigured. Please try again.", 502)
    raise ApiError("The AI gave an unexpected answer. Please try again.", 502)


def save_history(kind, result):
    history.insert_one({"user_id": uid(), "type": kind, "result": result, "created_at": now()})


def iso(dt):
    return dt.isoformat() if dt else None
