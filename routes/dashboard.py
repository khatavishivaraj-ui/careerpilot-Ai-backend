from collections import Counter
from flask import Blueprint, jsonify

from extensions import history, resumes, mock_sessions, coding_submissions
from flask import request
from utils import token_required, uid, iso
from routes.jobs import match_jobs

bp = Blueprint("dashboard", __name__)

STEPS = [  # key, label, link, hint
    ("account", "Create your account", "profile.html", ""),
    ("profile", "Complete your profile", "profile.html", "Add your college and the role you are aiming for."),
    ("resume", "Upload your resume", "resume.html", "Get a score and a list of fixes in about 15 seconds."),
    ("ats", "Check a job description", "ats.html", "Paste a real job post and see which keywords you are missing."),
    ("skillgap", "Find your skill gap", "skillgap.html", "Get a week-by-week plan for the skills you lack."),
    ("interview", "Practise interviews", "mock.html", "Run a five-question mock interview and read the feedback."),
    ("coding", "Solve a coding problem", "coding.html", "Pick an easy problem and submit your solution for review."),
    ("aptitude", "Take an aptitude test", "aptitude.html", "Ten questions, ten minutes."),
]


def describe(h):
    r, t = h.get("result", {}), h["type"]
    return {
        "resume": ("Resume analyzed", f"Score {r.get('score')}/100"),
        "ats": ("ATS check", f"{r.get('match_percent')}% match"),
        "skillgap": ("Skill gap report", str(r.get("role", ""))),
        "interview_questions": ("Interview questions", f"{r.get('role', '')}, {r.get('category', '')}"),
        "interview_feedback": ("Answer reviewed", f"Score {r.get('score')}/10"),
        "mock_interview": ("Mock interview", f"{r.get('role', '')}, average {r.get('average')}/10"),
        "coding": ("Code review", f"{r.get('problem', '')}: {r.get('verdict', '')}"),
        "aptitude": ("Aptitude test", f"{r.get('score')} of {r.get('total')} correct"),
    }.get(t, (t, ""))


def mean(values):
    return round(sum(values) / len(values)) if values else None


@bp.get("/api/dashboard")
@token_required
def dashboard():
    user = request.user
    items = list(history.find({"user_id": uid()}).sort("created_at", -1).limit(500))   # newest first
    types = Counter(h["type"] for h in items)
    resume = resumes.find_one({"user_id": uid()})

    apt = [h["result"].get("percent", 0) for h in items if h["type"] == "aptitude"]
    mocks = [h["result"].get("average", 0) * 10 for h in items if h["type"] == "mock_interview"]
    ats_latest = next((h["result"].get("match_percent") for h in items if h["type"] == "ats"), None)
    resume_score = resume["analysis"]["score"] if resume else None

    answers = sum(len(s["answers"]) for s in mock_sessions.find({"user_id": uid()}, {"answers": 1}))
    solved = len({s["problem_id"] for s in coding_submissions.find({"user_id": uid(), "verdict": "Correct"})})
    scores = [x for x in (resume_score, ats_latest, mean(apt), mean(mocks)) if x is not None]

    profile = user.get("profile", {})
    done = {"account": True, "profile": bool(profile.get("college") and profile.get("target_role")),
            "resume": bool(resume), "ats": types["ats"] > 0, "skillgap": types["skillgap"] > 0,
            "interview": types["interview_feedback"] + types["mock_interview"] > 0,
            "coding": types["coding"] > 0, "aptitude": types["aptitude"] > 0}
    steps = [{"key": k, "label": label, "link": link, "done": done[k]} for k, label, link, _ in STEPS]
    nxt = next(({"label": label, "link": link, "hint": hint} for k, label, link, hint in STEPS if not done[k]), None)

    return jsonify(
        name=user["name"], readiness=mean(scores), steps=steps, next=nxt,
        progress_percent=round(sum(done.values()) / len(done) * 100),
        stats={"resume_score": resume_score, "ats_checks": types["ats"], "interviews": types["interview_feedback"] + answers,
               "aptitude_avg": mean(apt), "coding_solved": solved, "jobs_matched": len(match_jobs(resume["text"])) if resume else 0},
        recent=[{"label": describe(h)[0], "detail": describe(h)[1], "created_at": iso(h["created_at"])} for h in items[:8]])