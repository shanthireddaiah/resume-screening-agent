"""
Generate sample Job Description and Resume files (TXT, PDF, DOCX)
for end-to-end Resume Screening Agent verification.
"""

import os
import sys

# Ensure output directories exist
SAMPLES_DIR = os.path.dirname(os.path.abspath(__file__))
RESUMES_DIR = os.path.join(SAMPLES_DIR, "resumes")
os.makedirs(RESUMES_DIR, exist_ok=True)

# 1. Job Description
JD_CONTENT = """Job Title: Senior Machine Learning Engineer
Department: Artificial Intelligence & Core Engineering

Role Overview:
We are seeking an experienced Senior Machine Learning Engineer to lead the design, development, and deployment of production AI models. The ideal candidate will have hands-on expertise with Python, PyTorch, Scikit-Learn, MLOps, Docker, and SQL, along with a track record of building NLP, Deep Learning, and Transformers solutions exposed via REST API endpoints.

Key Responsibilities:
- Design and deploy deep learning models using PyTorch and Scikit-Learn.
- Build automated MLOps pipelines and containerize applications with Docker.
- Query large scale datasets with SQL and cloud infrastructure on AWS.
- Implement state-of-the-art NLP models using Transformers and HuggingFace.
- Implement CI/CD automation for model training and service monitoring.

Required Qualifications & Skills:
- Experience: 5+ years of experience in Machine Learning and Software Engineering.
- Required Skills: Python, PyTorch, Scikit-Learn, MLOps, Docker, SQL, NLP, Deep Learning, Transformers, AWS, CI/CD, REST API.
- Education: Master's or Bachelor's degree in Computer Science, Data Science, or AI.
"""

with open(os.path.join(SAMPLES_DIR, "jd_ml_engineer.txt"), "w", encoding="utf-8") as f:
    f.write(JD_CONTENT)

print(f"Created JD: {os.path.join(SAMPLES_DIR, 'jd_ml_engineer.txt')}")

# 2. Candidate 1: Alice Smith (TXT - Strongest match ~90+ score)
CANDIDATE_1_TXT = """Alice Smith
Email: alice.smith@example.com | Phone: (555) 012-3456 | Location: San Francisco, CA

PROFESSIONAL SUMMARY
Senior Machine Learning Engineer with 6+ years of experience building and deploying scalable AI systems in production. Expert in Python, PyTorch, Scikit-Learn, MLOps, Docker, and cloud deployments on AWS.

WORK EXPERIENCE
Lead ML Engineer | AI Innovations Inc. (2020 - Present)
- Led a team of 4 engineers building NLP solutions using PyTorch, Transformers, and HuggingFace.
- Built automated MLOps pipelines and deployed microservices via Docker and Kubernetes using CI/CD.
- Designed high-throughput REST API endpoints in Python using FastAPI for real-time model inference.
- Handled SQL databases (PostgreSQL) and AWS cloud infrastructure for dataset processing.
- 6 years of experience in Machine Learning and software development.

EDUCATION
Master's in Computer Science, Stanford University (2018)

TECHNICAL SKILLS
Python, PyTorch, Scikit-Learn, MLOps, Docker, SQL, NLP, Deep Learning, Transformers, AWS, CI/CD, REST API, Git, Linux
"""

with open(os.path.join(RESUMES_DIR, "candidate1_alice_smith.txt"), "w", encoding="utf-8") as f:
    f.write(CANDIDATE_1_TXT)

# 3. Candidate 2: Bob Jones (TXT - Moderate match ~50 score)
CANDIDATE_2_TXT = """Bob Jones
Email: bob.jones@example.com | Phone: (555) 987-6543 | Location: Austin, TX

SUMMARY
Data Scientist with 3 years of experience in predictive modeling, data analysis, and statistical analysis.

WORK EXPERIENCE
Data Scientist | Data Analytics Corp (2021 - Present)
- Developed machine learning models using Python, Scikit-Learn, and Pandas for customer churn prediction.
- Executed SQL queries to clean and analyze data from PostgreSQL relational databases.
- Utilized Git for version control and basic Linux scripting for task scheduling.
- Total 3 years experience in data analytics and modeling.

EDUCATION
Bachelor's in Applied Mathematics, UT Austin

SKILLS
Python, SQL, Scikit-Learn, Pandas, NumPy, Statistics, Git, Linux
"""

with open(os.path.join(RESUMES_DIR, "candidate2_bob_jones.txt"), "w", encoding="utf-8") as f:
    f.write(CANDIDATE_2_TXT)

# 4. Candidate 3: Charlie Brown (TXT - Weak match ~15 score)
CANDIDATE_3_TXT = """Charlie Brown
Email: charlie.brown@example.com | Phone: (555) 456-7890

OBJECTIVE
Junior Frontend Developer seeking opportunities to build responsive web applications.

WORK EXPERIENCE
Junior Web Developer | WebCraft LLC (2023 - Present)
- Built interactive web UI components using React, JavaScript, HTML, and CSS.
- Collaborated with design team using Git for codebase management.
- 1 year experience in web development.

EDUCATION
Bachelor's in Information Technology

SKILLS
React, JavaScript, HTML, CSS, Git
"""

with open(os.path.join(RESUMES_DIR, "candidate3_charlie_brown.txt"), "w", encoding="utf-8") as f:
    f.write(CANDIDATE_3_TXT)


# 5. Candidate 4: Diana Prince (PDF - Strong match ~75 score)
def create_diana_pdf(filepath: str):
    pdf_text_lines = [
        "Diana Prince",
        "Email: diana.prince@example.com | Phone: (555) 777-8888",
        "",
        "PROFESSIONAL SUMMARY",
        "Senior AI Researcher with 5 years experience specializing in Deep Learning,",
        "Python, PyTorch, Scikit-Learn, Docker, MLOps, SQL, and AWS infrastructure.",
        "",
        "WORK EXPERIENCE",
        "AI Research Engineer | Tech AI Lab (2019 - Present)",
        "- Architected deep learning models with PyTorch and Scikit-Learn.",
        "- Deployed containerized models with Docker and MLOps tools on AWS.",
        "- Wrote complex SQL pipelines for data ingestion.",
        "- 5 years experience in machine learning and data engineering.",
        "",
        "EDUCATION",
        "Master's in Data Science",
        "",
        "TECHNICAL SKILLS",
        "Python, PyTorch, Scikit-Learn, MLOps, Docker, SQL, Deep Learning, AWS, Git"
    ]

    stream_content = "BT\n/F1 11 Tf\n36 750 Td\n14 TL\n"
    for line in pdf_text_lines:
        escaped = line.replace("(", "\\(").replace(")", "\\)")
        stream_content += f"({escaped}) '\n"
    stream_content += "ET\n"

    stream_bytes = stream_content.encode("latin-1")
    stream_len = len(stream_bytes)

    header = "%PDF-1.4\n"
    obj1 = "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    obj2 = "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    obj3 = "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
    obj4 = "4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    obj5_head = f"5 0 obj\n<< /Length {stream_len} >>\nstream\n"
    obj5_tail = "\nendstream\nendobj\n"

    pos0 = 0
    pos1 = len(header.encode("latin-1"))
    pos2 = pos1 + len(obj1.encode("latin-1"))
    pos3 = pos2 + len(obj2.encode("latin-1"))
    pos4 = pos3 + len(obj3.encode("latin-1"))
    pos5 = pos4 + len(obj4.encode("latin-1"))
    xref_pos = pos5 + len(obj5_head.encode("latin-1")) + stream_len + len(obj5_tail.encode("latin-1"))

    xref = f"""xref
0 6
0000000000 65535 f 
{pos1:010d} 0000 n 
{pos2:010d} 0000 n 
{pos3:010d} 0000 n 
{pos4:010d} 0000 n 
{pos5:010d} 0000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
{xref_pos}
%%EOF
"""
    pdf_bytes = header.encode("latin-1") + obj1.encode("latin-1") + obj2.encode("latin-1") + obj3.encode("latin-1") + obj4.encode("latin-1") + obj5_head.encode("latin-1") + stream_bytes + obj5_tail.encode("latin-1") + xref.encode("latin-1")

    with open(filepath, "wb") as f:
        f.write(pdf_bytes)

create_diana_pdf(os.path.join(RESUMES_DIR, "candidate4_diana_prince.pdf"))


# 6. Candidate 5: Evans Wright (DOCX - Moderate/Junior match ~35 score)
def create_evans_docx(filepath: str):
    import docx
    doc = docx.Document()
    doc.add_heading("Evans Wright", level=1)
    doc.add_paragraph("Email: evans.wright@example.com | Phone: (555) 333-2222")
    doc.add_paragraph("SUMMARY\nJunior Data Analyst with 2 years experience using Python, SQL, and Tableau for business intelligence.")
    doc.add_paragraph("EXPERIENCE\nData Analyst | Retail BI Solutions (2022 - Present)\n- Built automated SQL queries and dashboards in Tableau.\n- Wrote basic Python scripts for data manipulation.\n- 2 years of experience in data reporting.")
    doc.add_paragraph("EDUCATION\nBachelor's in Information Systems")
    doc.add_paragraph("SKILLS\nPython, SQL, Tableau, Git, Linux")
    doc.save(filepath)

try:
    create_evans_docx(os.path.join(RESUMES_DIR, "candidate5_evans_wright.docx"))
    print("DOCX resume created successfully.")
except Exception as e:
    print(f"DOCX creation failed: {e}")

print("All sample files generated successfully!")
