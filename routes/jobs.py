import re
from flask import Blueprint, request, jsonify

from extensions import jobs, resumes
from utils import token_required, uid, text

bp = Blueprint("jobs", __name__)


def job_json(j):
    return {"id": str(j["_id"]), "title": j["title"], "company": j["company"], "location": j.get("location", ""),
            "type": j.get("type", "Internship"), "description": j.get("description", ""),
            "skills": j.get("skills", []), "apply_url": j.get("apply_url", "#")}


def has_skill(resume_text, skill):
    """True if the skill appears as a whole word (so 'C' does not match 'Can')."""
    pattern = r"(?<![a-z0-9+#])" + re.escape(skill.lower()) + r"(?![a-z0-9+#])"
    return re.search(pattern, resume_text) is not None


def match_jobs(resume_text):
    """Ranks every job by how many of its required skills appear in the resume. Returns only jobs with a match."""
    low = resume_text.lower()
    ranked = []
    for j in jobs.find():
        skills = j.get("skills", [])
        if not skills:
            continue
        matched = [s for s in skills if has_skill(low, s)]
        if matched:
            item = job_json(j)
            item.update(match_percent=round(len(matched) / len(skills) * 100), matched=matched,
                        missing=[s for s in skills if s not in matched])
            ranked.append(item)
    return sorted(ranked, key=lambda x: -x["match_percent"])


@bp.get("/api/jobs")
@token_required
def list_jobs():
    query = {}
    q = text(request.args.get("q"), 60)
    if q:
        rx = {"$regex": re.escape(q), "$options": "i"}
        query["$or"] = [{"title": rx}, {"company": rx}, {"skills": rx}]
    if request.args.get("type") in ("Internship", "Full-time"):
        query["type"] = request.args["type"]
    return jsonify(jobs=[job_json(j) for j in jobs.find(query).sort("_id", -1).limit(100)])


@bp.get("/api/jobs/recommended")
@token_required
def recommended():
    doc = resumes.find_one({"user_id": uid()})
    if not doc:
        return jsonify(has_resume=False, jobs=[])
    return jsonify(has_resume=True, jobs=match_jobs(doc["text"])[:12])
