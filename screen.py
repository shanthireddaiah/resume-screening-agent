"""
CLI Entry Point for Resume Screening Agent.

Usage:
  python screen.py --jd jd.txt --resumes ./resumes/ --out results
"""

import os
import sys
import argparse
import logging
from parser import parse_resume
from scorer import parse_jd, calculate_scores
from ranker import rank_and_export

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("screen")


def main():
    parser = argparse.ArgumentParser(
        description="Resume Screening Agent - Rank candidates against Job Description using NLP + heuristic scoring."
    )
    parser.add_argument(
        "--jd",
        required=True,
        help="Path to Job Description file (.txt)"
    )
    parser.add_argument(
        "--resumes",
        required=True,
        help="Path to directory containing candidate resumes (.pdf, .docx, .txt)"
    )
    parser.add_argument(
        "--out",
        default="results",
        help="Path to output directory for CSV and JSON results (default: 'results')"
    )

    args = parser.parse_args()

    # Validate inputs
    if not os.path.exists(args.jd):
        logger.error(f"Job description file not found: {args.jd}")
        sys.exit(1)

    if not os.path.exists(args.resumes):
        logger.error(f"Resumes directory not found: {args.resumes}")
        sys.exit(1)

    # 1. Load Job Description
    logger.info(f"Loading Job Description from {args.jd}...")
    with open(args.jd, "r", encoding="utf-8", errors="ignore") as f:
        jd_text = f.read()

    if not jd_text.strip():
        logger.error(f"Job description file {args.jd} is empty.")
        sys.exit(1)

    jd_info = parse_jd(jd_text)
    logger.info(
        f"JD Parsed successfully. Required skills found: {jd_info['required_skills']}, "
        f"Target Experience: {jd_info['target_experience']} years"
    )

    # 2. Collect Resume Files
    resume_files = []
    valid_extensions = {".pdf", ".docx", ".doc", ".txt"}

    if os.path.isfile(args.resumes):
        resume_files = [args.resumes]
    else:
        for root, _, files in os.walk(args.resumes):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in valid_extensions:
                    resume_files.append(os.path.join(root, file))

    if not resume_files:
        logger.error(f"No valid resume files (.pdf, .docx, .txt) found in {args.resumes}")
        sys.exit(1)

    logger.info(f"Found {len(resume_files)} resume file(s) to process.")

    # 3. Parse Resumes
    parsed_resumes = []
    for filepath in resume_files:
        logger.info(f"Parsing: {os.path.basename(filepath)}...")
        parsed_data = parse_resume(filepath)
        if parsed_data.get("error"):
            logger.warning(
                f"Warning during parsing of {os.path.basename(filepath)}: {parsed_data['error']}. Candidate included with fallback state."
            )
        parsed_resumes.append(parsed_data)

    # 4. Score Candidates
    logger.info("Computing relevance scores (TF-IDF similarity, skill overlap, experience match)...")
    scored_candidates = calculate_scores(jd_info, parsed_resumes)

    # 5. Rank and Export Results
    logger.info(f"Exporting ranked results to '{args.out}'...")
    export_info = rank_and_export(scored_candidates, args.out)

    logger.info("=" * 60)
    logger.info(f"SCREENING COMPLETE: Processed {export_info['total_ranked']} candidate(s).")
    logger.info(f"CSV Output:  {export_info['csv_path']}")
    logger.info(f"JSON Output: {export_info['json_path']}")
    logger.info("=" * 60)

    # Print Top Candidate Summary
    scored_candidates_sorted = sorted(scored_candidates, key=lambda x: x["final_score"], reverse=True)
    print("\n--- TOP RANKED CANDIDATES ---")
    for idx, cand in enumerate(scored_candidates_sorted[:3], start=1):
        print(f"{idx}. {cand['candidate_name']} - Score: {cand['final_score']}/100")
        print(f"   Skills Matched: {cand['matched_skills']}")
        print(f"   Reasoning: {cand['reasoning']}\n")


if __name__ == "__main__":
    main()
