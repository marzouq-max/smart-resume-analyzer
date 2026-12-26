import os, re
from collections import Counter

ROLE_SKILLS = {
    "Data Analyst": ["python", "sql", "excel", "power bi", "tableau", "statistics", "data visualization", "pandas"],
    "Web Developer": ["html", "css", "javascript", "react", "python", "git", "api", "responsive design"],
    "AI Engineer": ["python", "machine learning", "nlp", "data preprocessing", "tensorflow", "pytorch", "statistics", "sql"],
    "Cloud Engineer": ["aws", "azure", "cloud", "linux", "docker", "kubernetes", "networking", "python"],
    "Logistics Coordinator": ["logistics", "inventory", "warehouse", "supply chain", "transportation", "excel", "documentation", "vendor management"],
    "Supply Chain Analyst": ["supply chain", "forecasting", "inventory", "procurement", "excel", "sql", "data analysis", "erp"],
    "Airport Operations Executive": ["airport operations", "ground handling", "passenger service", "amadeus", "safety", "aviation", "coordination", "customer service"],
    "General": ["communication", "teamwork", "problem solving", "computer skills"]
}

SECTION_TERMS = {
    "contact": ["email", "phone", "mobile", "linkedin", "contact"],
    "summary": ["summary", "profile", "objective", "professional summary"],
    "skills": ["skills", "technical skills", "key skills", "competencies"],
    "education": ["education", "academic", "qualification", "degree"],
    "experience": ["experience", "employment", "work history", "internship"],
    "projects": ["projects", "project experience"]
}

def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if ext == ".docx":
        from docx import Document
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    raise ValueError("Only PDF and DOCX files are supported.")

def analyze_resume(text, role):
    lower = re.sub(r"\s+", " ", text.lower())
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.-]*", lower)
    word_count = len(words)
    sections = {name: any(term in lower for term in terms) for name, terms in SECTION_TERMS.items()}
    # Transparent rule-based scoring; weights total 100.
    weights = {"contact": 15, "summary": 10, "skills": 20, "education": 15, "experience": 20, "projects": 10}
    structure_points = sum(weight for key, weight in weights.items() if sections[key])
    length_points = 10 if 180 <= word_count <= 900 else (6 if 100 <= word_count < 180 or 900 < word_count <= 1200 else 2)
    resume_score = min(100, structure_points + length_points)

    required = ROLE_SKILLS.get(role, ROLE_SKILLS["General"])
    matched = [skill for skill in required if skill in lower]
    missing = [skill for skill in required if skill not in lower]
    ats_score = round((len(matched) / max(1, len(required))) * 100)

    suggestions = []
    section_advice = {
        "contact": "Add clear contact details, including a professional email and phone number.",
        "summary": "Add a short professional summary tailored to the target role.",
        "skills": "Create a clearly labelled skills section with relevant role-specific skills.",
        "education": "Include your qualification, institution and completion year.",
        "experience": "Describe work experience or internships using action verbs and measurable outcomes.",
        "projects": "Add relevant academic or practical projects and explain your contribution."
    }
    for section, present in sections.items():
        if not present: suggestions.append(section_advice[section])
    if missing:
        suggestions.append("Consider adding relevant skills only if you genuinely have them: " + ", ".join(missing[:6]) + ".")
    if word_count < 180:
        suggestions.append("Your resume appears brief. Add relevant details while keeping it concise.")
    elif word_count > 900:
        suggestions.append("Consider shortening the resume and prioritizing the most relevant information.")
    if not suggestions:
        suggestions.append("Your resume includes the main sections. Tailor achievements and keywords to each job description.")
    return {
        "resume_score": resume_score, "ats_score": ats_score,
        "matched_skills": matched, "missing_skills": missing,
        "suggestions": suggestions, "sections": sections,
        "word_count": word_count, "role": role,
        "disclaimer": "This is an educational rule-based estimate, not a real employer ATS decision."
    }
