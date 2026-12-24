"""Run once after setting up .env:   python seed.py
Loads sample jobs, aptitude questions and coding problems, and creates the admin account."""
import os
import config
from werkzeug.security import generate_password_hash
from extensions import users, jobs, aptitude_qs, coding_problems, ensure_indexes
from utils import now
from seed_data import JOBS, APTITUDE, CODING

ensure_indexes()

if jobs.count_documents({}) == 0:
    jobs.insert_many([{"title": t, "company": c, "location": loc, "type": ty, "skills": sk,
                       "description": d, "apply_url": "https://example.com/careers"} for t, c, loc, ty, sk, d in JOBS])
    print(f"Added {len(JOBS)} sample jobs (replace them from the Admin Panel with real listings)")

if aptitude_qs.count_documents({}) == 0:
    aptitude_qs.insert_many([{"topic": t, "question": q, "options": o, "answer": a, "explanation": e}
                             for t, q, o, a, e in APTITUDE])
    print(f"Added {len(APTITUDE)} aptitude questions")

if coding_problems.count_documents({}) == 0:
    coding_problems.insert_many([{"title": t, "difficulty": d, "topic": tp, "description": desc, "examples": ex, "constraints": con}
                                 for t, d, tp, desc, ex, con in CODING])
    print(f"Added {len(CODING)} coding problems")

email, password = os.getenv("ADMIN_EMAIL", "").lower().strip(), os.getenv("ADMIN_PASSWORD", "")
if email and len(password) >= 8:
    if users.find_one({"email": email}):
        users.update_one({"email": email}, {"$set": {"role": "admin"}})
        print("Existing user promoted to admin:", email)
    else:
        users.insert_one({"name": "Administrator", "email": email, "password": generate_password_hash(password),
                          "role": "admin", "profile": {}, "created_at": now()})
        print("Admin account created:", email)
else:
    print("No admin created. Set ADMIN_EMAIL and ADMIN_PASSWORD (8+ characters) in .env and run again.")