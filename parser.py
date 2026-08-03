"""
Resume Parser Module for Resume Screening Agent.

Extracts plain text and candidate metadata (Name, Skills, Experience, Education)
from PDF, DOCX, and TXT resume files.
"""

import os
import re
import logging
from typing import Dict, List, Any, Optional

# Optional imports for document types
try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import docx
except ImportError:
    docx = None

logger = logging.getLogger("parser")

# ==============================================================================
# FIXED REFERENCE SKILL DICTIONARY
# ==============================================================================
# This is a fixed reference list of common AI/ML and software engineering skills
# used for deterministic keyword matching against parsed resume and JD text.
SKILL_KEYWORDS: List[str] = [
    "python", "sql", "machine learning", "tensorflow", "pytorch", "scikit-learn",
    "nlp", "django", "aws", "git", "java", "c++", "docker", "kubernetes",
    "pandas", "numpy", "keras", "opencv", "fastapi", "flask", "react",
    "spark", "hadoop", "rest api", "deep learning", "computer vision",
    "statistics", "data engineering", "tableau", "power bi", "nosql",
    "mongodb", "postgresql", "gcp", "azure", "mlops", "transformers",
    "huggingface", "ci/cd", "linux", "bash", "r", "scala"
]

# Non-name title indicators and section headings to skip during name extraction
HEADER_TITLES_TO_SKIP = {
    "resume", "curriculum vitae", "cv", "personal resume", "profile",
    "summary", "professional summary", "contact", "education", "experience",
    "work experience", "skills", "projects", "objective", "work history",
    "career summary", "about me"
}


def extract_text_from_txt(filepath: str) -> str:
    """Extract text from plain text file with UTF-8 and encoding fallbacks."""
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            with open(filepath, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    logger.warning(f"Failed to read TXT file with standard encodings: {filepath}")
    return ""


def extract_text_from_pdf(filepath: str) -> str:
    """Extract text from PDF file using pypdf."""
    if pypdf is None:
        logger.error("pypdf package is not installed. PDF parsing unavailable.")
        return ""
    text_chunks = []
    try:
        reader = pypdf.PdfReader(filepath)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text_chunks.append(extracted)
        return "\n".join(text_chunks)
    except Exception as e:
        logger.warning(f"Error reading PDF file {filepath}: {e}")
        return ""


def extract_text_from_docx(filepath: str) -> str:
    """Extract text from DOCX file using python-docx."""
    if docx is None:
        logger.error("python-docx package is not installed. DOCX parsing unavailable.")
        return ""
    try:
        doc = docx.Document(filepath)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
    except Exception as e:
        logger.warning(f"Error reading DOCX file {filepath}: {e}")
        return ""


def extract_text(filepath: str) -> str:
    """Main text extractor delegating by file extension."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_docx(filepath)
    elif ext == ".txt":
        return extract_text_from_txt(filepath)
    else:
        logger.warning(f"Unsupported file format: {ext} for file {filepath}")
        return ""


def extract_name(text: str, default_filename: str = "") -> str:
    """
    Extract candidate name from resume text handling edge cases:
    - Skips initial header titles (e.g. 'Resume', 'Curriculum Vitae', 'CV')
    - Skips decorative lines ('---', '===', '***')
    - Skips section headings (e.g. 'SUMMARY', 'EDUCATION')
    - Finds the first line containing 2-4 capitalized words without numbers/symbols.
    - Falls back to clean filename if no valid name line is found.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines:
        cleaned_line = line.strip()

        # Skip decorative divider lines
        if re.match(r"^[\-=\*\_]{3,}$", cleaned_line):
            continue

        lower_line = cleaned_line.lower()

        # Skip explicit document titles or section headers
        if lower_line in HEADER_TITLES_TO_SKIP:
            continue
        if any(lower_line.startswith(prefix) for prefix in ["resume of", "cv of", "curriculum vitae:"]):
            cleaned_line = re.sub(r"^(resume of|cv of|curriculum vitae:)\s*", "", cleaned_line, flags=re.IGNORECASE).strip()
            lower_line = cleaned_line.lower()

        # Check if line contains digits, email (@), phone indicators, or URLs
        if re.search(r"[\d@:\/\|\\]", cleaned_line):
            continue

        # Check if line looks like a person's name (2-4 words, capitalized/title case)
        words = cleaned_line.split()
        if 2 <= len(words) <= 4:
            # Verify each word starts with an uppercase letter or initial (e.g. "John M. Smith", "Alex Van Berg")
            if all(re.match(r"^[A-Z][a-zA-Z\.]*$", w) for w in words):
                return cleaned_line

    # Fallback to deriving candidate name from filename
    if default_filename:
        base = os.path.splitext(os.path.basename(default_filename))[0]
        # Clean filename like 'resume_01_john_doe' -> 'John Doe'
        cleaned = re.sub(r"^(resume[_\-\s]*\d*[_\-\s]*|cv[_\-\s]*)", "", base, flags=re.IGNORECASE)
        words = [w.capitalize() for w in cleaned.replace("_", " ").replace("-", " ").split() if w]
        if words:
            return " ".join(words)
        return base

    return "Unknown Candidate"


def extract_skills(text: str) -> List[str]:
    """
    Extract technical skills present in text matching the fixed reference dictionary.
    Uses regex word boundaries to prevent substring false-positives.
    """
    matched = []
    text_lower = text.lower()

    for skill in SKILL_KEYWORDS:
        # Special regex handling for skills with punctuation like c++, rest api, ci/cd
        if skill == "c++":
            pattern = r"\bc\+\+\b"
        elif "/" in skill or "-" in skill:
            pattern = re.escape(skill)
        else:
            pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, text_lower):
            matched.append(skill)

    return sorted(list(set(matched)))


def extract_experience(text: str) -> float:
    """
    Extract total years of experience using regex patterns.
    Looks for phrases like '5+ years of experience', '3 yrs exp', or explicit totals.
    Returns numeric years (float/int).
    """
    # Pattern 1: Explicit statements like '5+ years of experience' or '7 years experience'
    match = re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)", text, re.IGNORECASE)
    if match:
        return float(match.group(1))

    # Pattern 2: 'Experience: 4 years' or 'Over 6 years'
    match = re.search(r"(?:over|around|approx|minimum)?\s*(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", text, re.IGNORECASE)
    if match:
        return float(match.group(1))

    # Pattern 3: Look for date ranges e.g. 2018 - 2023
    years_found = re.findall(r"\b(19\d\d|20\d\d)\b", text)
    if len(years_found) >= 2:
        ints = [int(y) for y in years_found]
        span = max(ints) - min(ints)
        if 1 <= span <= 40:
            return float(span)

    return 0.0


def extract_education(text: str) -> str:
    """
    Extract highest degree level found in the resume.
    Returns degree title ('Ph.D.', 'Master\'s', 'Bachelor\'s', or 'Not Specified').
    """
    text_lower = text.lower()
    if re.search(r"\b(ph\.?d\.?|doctorate|doctor of philosophy)\b", text_lower):
        return "Ph.D."
    elif re.search(r"\b(master|masters|m\.s\.|m\.tech|m\.sc|mba)\b", text_lower):
        return "Master's"
    elif re.search(r"\b(bachelor|bachelors|b\.s\.|b\.tech|b\.sc|b\.a\.)\b", text_lower):
        return "Bachelor's"
    elif re.search(r"\b(associate|diploma)\b", text_lower):
        return "Associate Degree"
    return "Not Specified"


def parse_resume(filepath: str) -> Dict[str, Any]:
    """
    Parses a resume file and extracts structured information.
    Handles malformed or empty files gracefully.
    """
    if not os.path.exists(filepath):
        logger.warning(f"File not found: {filepath}")
        return {
            "file_path": filepath,
            "raw_text": "",
            "candidate_name": extract_name("", filepath),
            "skills": [],
            "years_of_experience": 0.0,
            "education": "Not Specified",
            "error": "File not found"
        }

    raw_text = extract_text(filepath)
    if not raw_text.strip():
        logger.warning(f"Empty or unreadable content extracted from resume: {filepath}")
        candidate_name = extract_name("", filepath)
        return {
            "file_path": filepath,
            "raw_text": "",
            "candidate_name": candidate_name,
            "skills": [],
            "years_of_experience": 0.0,
            "education": "Not Specified",
            "error": "Empty or unreadable text"
        }

    candidate_name = extract_name(raw_text, filepath)
    skills = extract_skills(raw_text)
    experience = extract_experience(raw_text)
    education = extract_education(raw_text)

    return {
        "file_path": filepath,
        "raw_text": raw_text,
        "candidate_name": candidate_name,
        "skills": skills,
        "years_of_experience": experience,
        "education": education,
        "error": None
    }
