# Resume Screening Agent

A lightweight, automated candidate resume screening system built in Python. It ranks candidate resumes against a target Job Description (JD) using NLP text vectorization (TF-IDF + Cosine Similarity) and heuristic domain metrics (skill overlap matching & experience level scoring).

---

## Features

- **Multi-Format Resume Support**: Parses `.pdf`, `.docx`, and `.txt` resumes.
- **NLP + Heuristic Scoring**: Combines TF-IDF semantic vector similarity, keyword skill overlap, and experience level matching.
- **Robust Metadata Extraction**: Extracts candidate name, technical skills, years of experience, and highest education degree.
- **Dual Export Options**: Generates structured JSON (`results.json`) and tabular CSV (`results.csv`) reports containing candidate ranks, scores, matched skills, missing skills, and detailed reasoning.
- **Batch Processing**: Verified handling of batch volumes (10+ resumes in `--resumes` directory).
- **Safe Path Handling**: Handled space-containing directory paths cleanly across all Operating Systems.

---

## Setup & Installation

> [!NOTE]
> **No API keys required** — this agent runs entirely locally using TF-IDF and rule-based heuristic scoring without making any external LLM API calls.

### Requirements
- **Python**: 3.10+ (Tested on Python 3.14)
- **Virtual Environment**: Recommended

### 1. Clone & Set Up Environment

```bash
# Navigate to project directory
cd resume-screening-agent

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Linux/macOS:
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Usage

Execute `screen.py` via command line by passing the path to a Job Description file (`--jd`), a directory of candidate resumes (`--resumes`), and an output directory (`--out`):

```bash
python screen.py --jd "samples/jd_ml_engineer.txt" --resumes "samples/resumes" --out "results"
```

> [!TIP]
> The resume processing pipeline has been verified to seamlessly process directories containing **10+ resumes** in a single run, satisfying batch processing requirements.

### Sample Quick-Start Demo

To generate sample test data and run a demonstration test:

```bash
# 1. Generate sample JD and candidate resumes (TXT, PDF, DOCX)
python samples/generate_samples.py

# 2. Run resume screening pipeline
python screen.py --jd "samples/jd_ml_engineer.txt" --resumes "samples/resumes" --out "samples/results"
```

Sample output reports will be generated in `samples/results/results.csv` and `samples/results/results.json`.

---

## Scoring Methodology & Formula

Candidate relevance scores are calculated on a `0.0` to `100.0` scale using a weighted combination of three distinct signals:

$$\text{Final Score} = (0.5 \times \text{TF-IDF Cosine Similarity} \times 100) + (0.3 \times \text{Skill Overlap \%}) + (0.2 \times \text{Experience Match Score})$$

### 1. TF-IDF Cosine Similarity (50% Weight)
Calculates term-frequency inverse-document-frequency text vectors for the JD and candidate resume, measuring global semantic text alignment using Scikit-Learn.

### 2. Skill Overlap Percentage (30% Weight)
Extracts required technical skills present in the JD and computes the percentage matched by candidate resumes against a fixed skill dictionary (e.g. Python, PyTorch, SQL, MLOps, AWS, Docker):

$$\text{Skill Overlap \%} = \frac{|\text{Candidate Skills} \cap \text{Required JD Skills}|}{|\text{Required JD Skills}|} \times 100$$

### 3. Experience Match Score (20% Weight)
Parses years of experience from resume text and compares against target years from JD:
- If Candidate Experience $\ge$ Target Experience: Score = `100.0`
- Otherwise: Score = $\frac{\text{Candidate Experience}}{\text{Target Experience}} \times 100$

---

## Sample Output

Below is an actual JSON candidate entry generated in [`samples/results/results.json`](samples/results/results.json):

```json
{
  "candidate_name": "Alice Smith",
  "final_score": 77.77,
  "matched_skills": [
    "aws",
    "ci/cd",
    "deep learning",
    "docker",
    "huggingface",
    "machine learning",
    "mlops",
    "nlp",
    "python",
    "pytorch",
    "rest api",
    "scikit-learn",
    "sql",
    "transformers"
  ],
  "missing_skills": [],
  "reasoning": "Candidate achieved a TF-IDF similarity of 55.5% with 14/14 required skills matched (aws, ci/cd, deep learning, docker, huggingface, machine learning, mlops, nlp, python, pytorch, rest api, scikit-learn, sql, transformers). Brings 6.0 years experience relative to target 5.0 years (matched missing skills: none)."
}
```

Pre-computed sample results:
- **[`samples/results/results.csv`](samples/results/results.csv)**: Tabular CSV summary for spreadsheet review.
- **[`samples/results/results.json`](samples/results/results.json)**: Detailed JSON records containing candidate ranks, scores, skills, and reasoning.

---

## Tradeoffs & Limitations

1. **Deterministic Skill Matching**: Skill extraction relies on regex keyword matching against a defined dictionary (`parser.py`). While accurate and fast, non-standard skill synonyms (e.g., "PyTorch" vs "torch") require explicit dictionary mapping.
2. **Regex Experience Extraction**: Years of experience are parsed using regex patterns (e.g., `"5+ years of experience"` or date ranges). Complex or non-standard formatting may fall back to `0.0` years if unspecified.
3. **TF-IDF vs LLM Embeddings**: TF-IDF provides fast, deterministic, zero-cost scoring without external API dependencies. For deeper contextual nuance (e.g., domain transfers or soft skill evaluation), LLM embedding models could be integrated.
