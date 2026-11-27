from flask import Flask, render_template, request, flash
import os

from utils.resume_parser import parse_resume, ResumeError
from utils.skill_extractor import extract_skills
from utils.weighted_skill_scorer import calculate_weighted_score
from utils.skill_scorer import get_strength_level
from utils.resource_recommender import recommend_resources
from utils.feedback_generator import generate_feedback
from utils.resume_structure_analyzer import analyze_resume_structure
from data.job_roles import JOB_ROLES

app = Flask(__name__)
app.secret_key = "resume_analyzer_secret_key"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        resume_file = request.files.get("resume")
        job_role = request.form.get("job_role")

        if not resume_file or resume_file.filename == "":
            flash("Please upload a resume file.", "danger")
            return render_template("index.html", job_roles=JOB_ROLES)

        if not allowed_file(resume_file.filename):
            flash("Only PDF files are allowed.", "danger")
            return render_template("index.html", job_roles=JOB_ROLES)

        if not job_role or job_role not in JOB_ROLES:
            flash("Please select a valid job role.", "warning")
            return render_template("index.html", job_roles=JOB_ROLES)

        try:
            resume_text = parse_resume(resume_file.stream)
        except ResumeError as exc:
            flash(str(exc), "danger")
            return render_template("index.html", job_roles=JOB_ROLES)

        resume_skills = extract_skills(resume_text)
        job_skills_with_weight = JOB_ROLES[job_role]

        score, matched_skills, missing_skills = calculate_weighted_score(
            resume_skills, job_skills_with_weight
        )

        strength = get_strength_level(score)
        resources = recommend_resources(missing_skills)
        feedback, suggestions = generate_feedback(score, missing_skills)
        structure_feedback = analyze_resume_structure(resume_text)

        return render_template(
            "result.html",
            job_role=job_role,
            score=score,
            strength=strength,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            resources=resources,
            feedback=feedback,
            suggestions=suggestions,
            structure_feedback=structure_feedback
        )

    return render_template("index.html", job_roles=JOB_ROLES)


@app.errorhandler(413)
def upload_too_large(error):
    flash("Please upload a PDF smaller than 5 MB.", "danger")
    return render_template("index.html", job_roles=JOB_ROLES), 413


@app.get("/healthz")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    from waitress import serve
    serve(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
