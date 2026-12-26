import os, re, sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from analyzer import analyze_resume, extract_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH = os.path.join(BASE_DIR, "resumes.db")
ALLOWED_EXTENSIONS = {"pdf", "docx"}
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL, role TEXT NOT NULL,
            score INTEGER NOT NULL, ats_score INTEGER NOT NULL,
            missing_skills TEXT NOT NULL, suggestions TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")

init_db()  # Ensure the SQLite table exists when deployed with Gunicorn.

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    with db() as conn:
        recent = conn.execute("SELECT * FROM analyses ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("index.html", recent=recent)

@app.route("/analyze", methods=["POST"])
def analyze():
    uploaded = request.files.get("resume")
    role = request.form.get("role", "General")
    if not uploaded or not uploaded.filename:
        flash("Please choose a PDF or DOCX resume.", "error")
        return redirect(url_for("index"))
    if not allowed_file(uploaded.filename):
        flash("Unsupported file. Please upload a PDF or DOCX file.", "error")
        return redirect(url_for("index"))
    filename = secure_filename(uploaded.filename)
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    stored_name = f"{stamp}_{filename}"
    path = os.path.join(UPLOAD_DIR, stored_name)
    uploaded.save(path)
    try:
        resume_text = extract_text(path)
        if len(resume_text.strip()) < 40:
            raise ValueError("Not enough readable text was found. Try a text-based PDF or DOCX.")
        result = analyze_resume(resume_text, role)
        with db() as conn:
            cur = conn.execute("""INSERT INTO analyses
                (filename, role, score, ats_score, missing_skills, suggestions, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (filename, role, result["resume_score"], result["ats_score"],
                 ", ".join(result["missing_skills"]), " | ".join(result["suggestions"]),
                 datetime.now().strftime("%Y-%m-%d %H:%M")))
            analysis_id = cur.lastrowid
        return render_template("result.html", result=result, filename=filename, role=role, analysis_id=analysis_id)
    except Exception as exc:
        try: os.remove(path)
        except OSError: pass
        flash(f"Could not analyze this file: {exc}", "error")
        return redirect(url_for("index"))

@app.route("/history")
def history():
    with db() as conn:
        rows = conn.execute("SELECT * FROM analyses ORDER BY id DESC").fetchall()
    return render_template("history.html", rows=rows)

@app.route("/about")
def about():
    return render_template("about.html")

@app.errorhandler(413)
def too_large(_):
    flash("File is too large. Maximum upload size is 8 MB.", "error")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
