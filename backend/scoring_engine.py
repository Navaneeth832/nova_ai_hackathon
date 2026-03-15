from __future__ import annotations

import math
import re
from datetime import datetime
from typing import Dict, List



def _normalize(value: float, min_v: float, max_v: float) -> float:
    if max_v == min_v:
        return 50.0
    return max(0.0, min(100.0, ((value - min_v) / (max_v - min_v)) * 100.0))



def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z]{2,}", text.lower())



def _cosine_similarity(a: str, b: str) -> float:
    wa = _tokenize(a)
    wb = _tokenize(b)
    if not wa or not wb:
        return 0.0

    vocab = sorted(set(wa + wb))
    va = [wa.count(token) for token in vocab]
    vb = [wb.count(token) for token in vocab]

    dot = sum(x * y for x, y in zip(va, vb))
    na = math.sqrt(sum(x * x for x in va))
    nb = math.sqrt(sum(y * y for y in vb))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)



def score_candidates(job_description: str, candidates: List[Dict]) -> List[Dict]:
    if not candidates:
        return []

    now_year = datetime.utcnow().year
    raw_quality, raw_activity, raw_auth = [], [], []

    for c in candidates:
        stars = c.get("stars", 0)
        repo_count = len(c.get("top_repositories", []))
        descriptions = " ".join(c.get("repo_descriptions", []))
        text_len = len(descriptions)

        quality = stars * 0.6 + repo_count * 8 + (text_len / 40)
        activity = repo_count * 15 + min(stars, 200) * 0.2
        authenticity = 30 + min(repo_count * 7, 45) + (10 if "demo" not in c.get("username", "") else 0)

        c["_raw_quality"] = quality
        c["_raw_activity"] = activity
        c["_raw_auth"] = authenticity
        c["_year"] = now_year

        raw_quality.append(quality)
        raw_activity.append(activity)
        raw_auth.append(authenticity)

    for c in candidates:
        project_quality = _normalize(c["_raw_quality"], min(raw_quality), max(raw_quality))
        activity = _normalize(c["_raw_activity"], min(raw_activity), max(raw_activity))
        authenticity = _normalize(c["_raw_auth"], min(raw_auth), max(raw_auth))

        repo_text = " ".join(c.get("repo_descriptions", []))
        embedding_similarity = _cosine_similarity(job_description, repo_text) * 100

        final_score = (
            0.55 * embedding_similarity
            + 0.25 * project_quality
            + 0.15 * activity
            + 0.05 * authenticity
        )

        c["project_quality_score"] = round(project_quality, 2)
        c["repo_activity_score"] = round(activity, 2)
        c["authenticity_score"] = round(authenticity, 2)
        c["embedding_similarity"] = round(embedding_similarity, 2)
        c["final_score"] = round(final_score, 2)

        for k in ["_raw_quality", "_raw_activity", "_raw_auth", "_year"]:
            c.pop(k, None)

    return sorted(candidates, key=lambda x: x["final_score"], reverse=True)
