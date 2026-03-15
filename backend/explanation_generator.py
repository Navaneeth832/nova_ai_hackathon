from __future__ import annotations

from typing import Dict, List



def generate_candidate_explanation(analyzed_jd: Dict, candidate: Dict) -> str:
    must_have = set(analyzed_jd.get("must_have_skills", []))
    good_to_have = set(analyzed_jd.get("good_to_have_skills", []))
    combined_repo_text = " ".join(candidate.get("repo_descriptions", [])).lower()

    matched = sorted([skill for skill in must_have.union(good_to_have) if skill in combined_repo_text])
    missing = sorted([skill for skill in must_have if skill not in combined_repo_text])
    repos = ", ".join(candidate.get("top_repositories", [])[:3]) or "No highlighted repos"

    return (
        f"{candidate.get('username')} is a strong match because their repositories show evidence of "
        f"{', '.join(matched[:5]) or 'relevant engineering work'}. "
        f"Key supporting repositories: {repos}. "
        f"Potential gaps: {', '.join(missing[:5]) or 'No major skill gaps identified for must-have criteria'}."
    )



def attach_explanations(analyzed_jd: Dict, ranked_candidates: List[Dict]) -> List[Dict]:
    for candidate in ranked_candidates:
        candidate["explanation"] = generate_candidate_explanation(analyzed_jd, candidate)
    return ranked_candidates
