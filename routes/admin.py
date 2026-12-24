from flask import Blueprint, request, jsonify

from extensions import users, resumes, history, jobs, aptitude_qs
from utils import ApiError, admin_required, oid, text, str_list, delete_user_data, iso
from routes.jobs import job_json
from routes.practice import TOPICS

bp = Blueprint("admin", __name__)


@bp.get("/api/admin/stats")
@admin_required
def stats():
    activity = {r["_id"]: r["n"] for r in history.aggregate([{"$group": {"_id": "$type", "n": {"$sum": 1}}}])}
    scores = [r["analysis"]["score"] for r in resumes.find({}, {"analysis.score": 1})]
    return jsonify(students=users.count_documents({"role": "student"}), activity=activity,
                   total_activity=sum(activity.values()), jobs=jobs.count_documents({}),
                   questions=aptitude_qs.count_documents({}),
                   avg_resume_score=round(sum(scores) / len(scores)) if scores else None)


@bp.get("/api/admin/users")
@admin_required
def list_users():
    # only account details. Resumes and answers are private and never shown here.
    return jsonify([{"id": str(u["_id"]), "name": u["name"], "email": u["email"], "role": u.get("role", "student"),
                     "created_at": iso(u["created_at"])} for u in users.find().sort("created_at", -1).limit(300)])


@bp.delete("/api/admin/users/<uid_>")
@admin_required
def remove_user(uid_):
    user = users.find_one({"_id": oid(uid_)})
    if not user:
        raise ApiError("User not found", 404)
    if user.get("role") == "admin":
        raise ApiError("Administrator accounts cannot be deleted here", 403)
    delete_user_data(uid_)
    return jsonify(message="User deleted")


@bp.post("/api/admin/jobs")
@admin_required
def add_job():
    d = request.get_json(silent=True) or {}
    skills = [s.strip()[:40] for s in str(d.get("skills", "")).split(",") if s.strip()][:15]
    url = text(d.get("apply_url"), 300)
    if not text(d.get("title"), 120) or not text(d.get("company"), 120) or not skills:
        raise ApiError("Title, company and at least one skill are required")
    if not url.lower().startswith(("http://", "https://")):
        raise ApiError("The apply link must start with http:// or https://")
    job = {"title": text(d.get("title"), 120), "company": text(d.get("company"), 120),
           "location": text(d.get("location"), 80) or "Remote",
           "type": "Full-time" if d.get("type") == "Full-time" else "Internship",
           "skills": skills, "description": text(d.get("description"), 600), "apply_url": url}
    job["_id"] = jobs.insert_one(job).inserted_id
    return jsonify(job_json(job)), 201


@bp.delete("/api/admin/jobs/<jid>")
@admin_required
def remove_job(jid):
    jobs.delete_one({"_id": oid(jid)})
    return jsonify(message="Job removed")


@bp.get("/api/admin/questions")
@admin_required
def list_questions():
    return jsonify([{"id": str(q["_id"]), "topic": q["topic"], "question": q["question"]}
                    for q in aptitude_qs.find().sort("_id", -1).limit(300)])


@bp.post("/api/admin/questions")
@admin_required
def add_question():
    d = request.get_json(silent=True) or {}
    options = str_list(d.get("options"), 4, 150)
    answer = d.get("answer")
    if d.get("topic") not in TOPICS:
        raise ApiError("Choose a valid topic")
    if not text(d.get("question"), 500) or len(options) != 4:
        raise ApiError("A question and exactly four options are required")
    if not isinstance(answer, int) or not 0 <= answer <= 3:
        raise ApiError("Choose the correct option")
    q = {"topic": d["topic"], "question": text(d.get("question"), 500), "options": options,
         "answer": answer, "explanation": text(d.get("explanation"), 400)}
    aptitude_qs.insert_one(q)
    return jsonify(message="Question added"), 201


@bp.delete("/api/admin/questions/<qid>")
@admin_required
def remove_question(qid):
    aptitude_qs.delete_one({"_id": oid(qid)})
    return jsonify(message="Question removed")