# Smart Resume Analyzer with AI-Based Feedback
**SkillOrbit AI Capstone Project**  
**Student:** Marzouq  
**Student ID:** Not provided  
**Target submission:** 28 January 2027

## Overview
A Flask web application that accepts PDF/DOCX resumes, extracts text, calculates a transparent rule-based resume score, compares role-related keywords, and generates improvement suggestions.

## Features
1. PDF and DOCX resume upload (8 MB maximum).
2. Resume text extraction.
3. Resume completeness score out of 100.
4. Role-based keyword matching and ATS-style score.
5. Feedback and missing-skill suggestions.
6. Dashboard and analysis history stored in SQLite.

## Technology
Python, Flask, HTML, CSS, Bootstrap 5, SQLite, pypdf and python-docx.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `python -m venv venv` then `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python app.py`
6. Open `http://127.0.0.1:5000`

## Deployment (Render)
1. Push this folder to a GitHub repository.
2. In Render, create a new **Web Service** and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Choose a Python runtime supported by Render.
6. Deploy and test with a non-sensitive sample resume.

SQLite on some free hosting plans may not persist across redeployments or restarts. For a durable production deployment, configure a persistent disk or managed database.

## Scoring method
The resume score uses six section checks (contact 15, summary 10, skills 20, education 15, experience 20, projects 10) plus a length check (up to 10). ATS-style score is the percentage of predefined role keywords found in extracted text.

## Limitations and responsible use
- The application uses explainable keyword and section rules, not a trained AI model.
- It does not predict hiring outcomes or guarantee ATS acceptance.
- Keyword matching can miss synonyms and context.
- Scanned image-only PDFs may not yield text; OCR is not included.
- Do not upload confidential personal resumes to a public demo without consent.
- Suggested missing skills should only be added when the applicant genuinely has them.

## Project structure
- `app.py`: Flask routes, upload handling and database.
- `analyzer.py`: text extraction and analysis logic.
- `templates/`: web pages.
- `static/style.css`: interface styling.
- `sample_resumes/`: sample test resume.
