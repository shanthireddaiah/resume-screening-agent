"""
Scorer Module for Resume Screening Agent.

Calculates relevance scores using:
1. TF-IDF vectorization + Cosine Similarity (Scikit-Learn)
2. Skill overlap percentage matching against JD requirements
3. Experience match scoring against target years

Final Score Formula:
  final_score = (0.5 * tfidf_cosine_similarity * 100)
              + (0.3 * skill_overlap_percentage)
              + (0.2 * experience_match_score)
Clamped to [0, 100].
"""

import re
from typing import Dict, List, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from parser import SKILL_KEYWORDS, extract_skills, extract_experience, extract_education


def parse_jd(jd_text: str) -> Dict[str, Any]:
    """Extract required skills, target experience, and education requirement from JD."""
    required_skills = extract_skills(jd_text)
    target_experience = extract_experience(jd_text)
    if target_experience == 0.0:
        target_experience = 3.0  # Default target if unspecified in JD text

    target_education = extract_education(jd_text)

    return {
        "raw_text": jd_text,
        "required_skills": required_skills,
        "target_experience": target_experience,
        "target_education": target_education
    }


def compute_tfidf_similarities(jd_text: str, resume_texts: List[str]) -> List[float]:
    """
    Computes TF-IDF cosine similarity between JD text and each resume text.
    Returns a list of floats in the range [0.0, 1.0].
    """
    if not resume_texts:
        return []

    documents = [jd_text] + resume_texts
    vectorizer = TfidfVectorizer(stop_words="english", token_pattern=r"(?u)\b\w+\b")

    try:
        tfidf_matrix = vectorizer.fit_transform(documents)
        jd_vector = tfidf_matrix[0:1]
        resume_vectors = tfidf_matrix[1:]

        similarities = cosine_similarity(jd_vector, resume_vectors)[0]
        return [float(max(0.0, sim)) for sim in similarities]
    except Exception as e:
        # Fallback if text is empty or TF-IDF fails
        return [0.0] * len(resume_texts)


def calculate_scores(jd_info: Dict[str, Any], resume_data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Calculates final scores for all resumes against the parsed JD.
    Returns a list of updated candidate result dictionaries.
    """
    jd_text = jd_info["raw_text"]
    required_skills = jd_info["required_skills"]
    target_exp = jd_info["target_experience"]

    resume_texts = [r["raw_text"] for r in resume_data_list]
    tfidf_sims = compute_tfidf_similarities(jd_text, resume_texts)

    results = []

    for i, candidate in enumerate(resume_data_list):
        if candidate.get("error") and not candidate["raw_text"].strip():
            # Handle unreadable / malformed resume gracefully
            results.append({
                "candidate_name": candidate["candidate_name"],
                "final_score": 0.0,
                "tfidf_similarity_pct": 0.0,
                "skill_overlap_pct": 0.0,
                "experience_match_score": 0.0,
                "matched_skills": [],
                "missing_skills": required_skills,
                "candidate_experience": 0.0,
                "candidate_education": "Not Specified",
                "reasoning": f"Unreadable or empty resume file ({candidate.get('error')}). Assigned 0 score."
            })
            continue

        tfidf_sim = tfidf_sims[i]
        tfidf_component = tfidf_sim * 100.0

        # Skill overlap calculation
        cand_skills = set(candidate["skills"])
        req_skills = set(required_skills)

        matched_skills = sorted(list(cand_skills & req_skills))
        missing_skills = sorted(list(req_skills - cand_skills))

        if req_skills:
            skill_overlap_pct = (len(matched_skills) / len(req_skills)) * 100.0
        else:
            skill_overlap_pct = 100.0

        # Experience match calculation
        cand_exp = candidate["years_of_experience"]
        if target_exp > 0:
            if cand_exp >= target_exp:
                experience_match_score = 100.0
            else:
                experience_match_score = (cand_exp / target_exp) * 100.0
        else:
            experience_match_score = 100.0

        # Exact Formula Specified in Prompt:
        # final_score = (0.5 * tfidf_cosine_similarity * 100) + (0.3 * skill_overlap_percentage) + (0.2 * experience_match_score)
        raw_final_score = (0.5 * tfidf_component) + (0.3 * skill_overlap_pct) + (0.2 * experience_match_score)
        final_score = max(0.0, min(100.0, round(raw_final_score, 2)))

        # Concise 1-2 sentence reasoning generation
        matched_str = ", ".join(matched_skills) if matched_skills else "none"
        missing_str = ", ".join(missing_skills) if missing_skills else "none"

        reasoning = (
            f"Candidate achieved a TF-IDF similarity of {round(tfidf_component, 1)}% with {len(matched_skills)}/{len(req_skills)} "
            f"required skills matched ({matched_str}). "
            f"Brings {cand_exp} years experience relative to target {target_exp} years (matched missing skills: {missing_str})."
        )

        results.append({
            "candidate_name": candidate["candidate_name"],
            "final_score": final_score,
            "tfidf_similarity_pct": round(tfidf_component, 2),
            "skill_overlap_pct": round(skill_overlap_pct, 2),
            "experience_match_score": round(experience_match_score, 2),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "candidate_experience": cand_exp,
            "candidate_education": candidate["education"],
            "reasoning": reasoning
        })

    return results
