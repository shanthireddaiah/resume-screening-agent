"""
Ranker Module for Resume Screening Agent.

Sorts scored candidates by final relevance score and exports tabular CSV
and structured JSON output files.
"""

import os
import json
from typing import Dict, List, Any
import pandas as pd


def rank_and_export(scored_candidates: List[Dict[str, Any]], output_dir: str) -> Dict[str, str]:
    """
    Sorts candidates descending by final_score and saves results to CSV and JSON.
    Returns dictionary with output file paths.
    """
    # Sort candidates by final_score descending
    ranked = sorted(scored_candidates, key=lambda x: x["final_score"], reverse=True)

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    csv_path = os.path.join(output_dir, "results.csv")
    json_path = os.path.join(output_dir, "results.json")

    # Format JSON output
    json_records = []
    for cand in ranked:
        json_records.append({
            "candidate_name": cand["candidate_name"],
            "final_score": cand["final_score"],
            "matched_skills": cand["matched_skills"],
            "missing_skills": cand["missing_skills"],
            "reasoning": cand["reasoning"]
        })

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_records, f, indent=2, ensure_ascii=False)

    # Format CSV output (matched_skills and missing_skills as comma-separated strings for CSV readability)
    csv_records = []
    for cand in json_records:
        csv_records.append({
            "candidate_name": cand["candidate_name"],
            "final_score": cand["final_score"],
            "matched_skills": ", ".join(cand["matched_skills"]),
            "missing_skills": ", ".join(cand["missing_skills"]),
            "reasoning": cand["reasoning"]
        })

    df = pd.DataFrame(csv_records)
    df.to_csv(csv_path, index=False, encoding="utf-8")

    return {
        "csv_path": csv_path,
        "json_path": json_path,
        "total_ranked": len(ranked)
    }
