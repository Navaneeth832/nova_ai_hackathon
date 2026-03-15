from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

import requests

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_internships.json"
GITHUB_API = "https://api.github.com/search/repositories"


def _load_demo_candidates() -> List[Dict]:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("candidates", [])


def _group_repos_by_owner(items: List[Dict]) -> List[Dict]:
    grouped = defaultdict(lambda: {
        "username": "",
        "profile_url": "",
        "top_repositories": [],
        "stars": 0,
        "repo_descriptions": [],
    })

    for repo in items:
        owner = repo["owner"]["login"]
        entity = grouped[owner]
        entity["username"] = owner
        entity["profile_url"] = repo["owner"].get("html_url", f"https://github.com/{owner}")
        entity["top_repositories"].append(repo.get("name", ""))
        entity["repo_descriptions"].append(repo.get("description") or "")
        entity["stars"] += int(repo.get("stargazers_count", 0))

    output = []
    for candidate in grouped.values():
        candidate["top_repositories"] = candidate["top_repositories"][:5]
        candidate["repo_descriptions"] = candidate["repo_descriptions"][:5]
        output.append(candidate)

    return output


def search_github_candidates(keywords: List[str], use_demo_data: bool = True) -> List[Dict]:
    if use_demo_data:
        return _load_demo_candidates()

    query = "+".join(keywords[:8])
    headers = {}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": 50,
    }
    resp = requests.get(GITHUB_API, params=params, headers=headers, timeout=20)
    resp.raise_for_status()
    items = resp.json().get("items", [])
    return _group_repos_by_owner(items)
