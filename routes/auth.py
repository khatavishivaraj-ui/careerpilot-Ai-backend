import re
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import datetime

from extensions import users
from utils import (ApiError, now, make_token, token_required, public_user,
                   delete_user_data, uid, text)

bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@bp.post("/api/register")
def register():
    d = request.get_json(silent=True) or {}
    name = text(d.get("name"), 80)
    email = text(d.get("email"), 120).lower()
    password = str(d.get("password") or "")
    if not name or not EMAIL_RE.match(email):
        raise ApiError("Enter your name and a valid email")
    if len(password) < 8:
        raise ApiError("Password must be at least 8 characters")
    if users.find_one({"email": email}):
        raise ApiError("This email is already registered")
    user = {"name": name, "email": email, "password": generate_password_hash(password),
            "role": "student", "profile": {}, "created_at": now()}
    user["_id"] = users.insert_one(user).inserted_id
    return jsonify(token=make_token(user), user=public_user(user)), 201


@bp.post("/api/login")
def login():
    d = request.get_json(silent=True) or {}
    user = users.find_one({"email": text(d.get("email"), 120).lower()})
    if user and user.get("locked_until") and user["locked_until"] > now():
        raise ApiError("Too many failed attempts. Try again in 15 minutes.", 429)
    if not user or not check_password_hash(user["password"], str(d.get("password") or "")):
        if user:                                           # lock the account after 5 wrong passwords
            fails = user.get("failed_logins", 0) + 1
            change = {"failed_logins": fails}
            if fails >= 5:
                change = {"failed_logins": 0, "locked_until": now() + datetime.timedelta(minutes=15)}
            users.update_one({"_id": user["_id"]}, {"$set": change})
        raise ApiError("Invalid email or password", 401)
    users.update_one({"_id": user["_id"]}, {"$set": {"failed_logins": 0}, "$unset": {"locked_until": ""}})
    return jsonify(token=make_token(user), user=public_user(user))


@bp.get("/api/me")
@token_required
def me():
    return jsonify(public_user(request.user))


@bp.put("/api/profile")
@token_required
def update_profile():
    d = request.get_json(silent=True) or {}
    name = text(d.get("name"), 80)
    if not name:
        raise ApiError("Name cannot be empty")
    profile = {"college": text(d.get("college"), 120), "branch": text(d.get("branch"), 80),
               "year": text(d.get("year"), 20), "target_role": text(d.get("target_role"), 100)}
    users.update_one({"_id": request.user["_id"]}, {"$set": {"name": name, "profile": profile}})
    return jsonify(public_user(users.find_one({"_id": request.user["_id"]})))


@bp.delete("/api/account")
@token_required
def delete_account():
    d = request.get_json(silent=True) or {}
    if not check_password_hash(request.user["password"], str(d.get("password") or "")):
        raise ApiError("Wrong password", 403)
    if request.user.get("role") == "admin":
        raise ApiError("Administrator accounts cannot be deleted here", 403)
    delete_user_data(uid())
    return jsonify(message="Account deleted")