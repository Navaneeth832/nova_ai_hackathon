from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List

KNOWN_SKILLS = {
    "python",
    "javascript",
    "typescript",
    "react",
    "next.js",
    "node",
    "fastapi",
    "django",
    "flask",
    "sql",
    "postgresql",
    "sqlite",
    "docker",
    "kubernetes",
    "aws",
    "gcp",
    "machine learning",
    "nlp",
    "llm",
    "data structures",
    "algorithms",
    "tailwind",
    "api",
    "rest",
    "git",
    "ci/cd",
    "testing",
}

ROLE_HINTS = [
    "software engineer",
    "full-stack",
    "backend",
    "frontend",
    "machine learning",
    "data scientist",
    "ai engineer",
    "devops",
]



def _extract_role_title(job_description: str) -> str:
    lowered = job_description.lower()
    for hint in ROLE_HINTS:
        if hint in lowered:
            return hint.title() + " Intern"
    return "Software Engineering Intern"



def _extract_skills(job_description: str) -> Dict[str, List[str]]:
    lowered = job_description.lower()
    must_have, good_to_have = [], []

    for skill in KNOWN_SKILLS:
        if skill in lowered:
            context_match = re.search(rf"(must|required|strong|proficient).{{0,25}}{re.escape(skill)}", lowered)
            if context_match:
                must_have.append(skill)
            else:
                good_to_have.append(skill)

    must_have = sorted(set(must_have))
    good_to_have = sorted(set([s for s in good_to_have if s not in must_have]))
    return {"must_have": must_have[:10], "good_to_have": good_to_have[:10]}



def _extract_keywords(job_description: str) -> List[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z+.#/-]{2,}", job_description.lower())
    words = [w for w in words if w not in {"the", "and", "with", "for", "you", "our", "are", "will", "intern"}]
    common = [w for w, _ in Counter(words).most_common(20)]
    return common



def analyze_job_description(job_description: str) -> Dict[str, List[str] | str]:
    role_title = _extract_role_title(job_description)
    skills = _extract_skills(job_description)
    keywords = _extract_keywords(job_description)

    return {
        "role_title": role_title,
        "must_have_skills": skills["must_have"],
        "good_to_have_skills": skills["good_to_have"],
        "keywords": keywords,
    }
