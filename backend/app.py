from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from explanation_generator import attach_explanations
from github_search import search_github_candidates
from jd_analyzer import analyze_job_description
from models import (
    AnalyzeJDRequest,
    AnalyzeJDResponse,
    CandidateProfile,
    CandidateRecord,
    JobDescriptionRecord,
    RankCandidatesRequest,
    RankCandidatesResponse,
    SearchCandidatesRequest,
    SessionLocal,
    init_db,
)
from scoring_engine import score_candidates

app = FastAPI(title="NovaHire API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/analyze_jd", response_model=AnalyzeJDResponse)
def analyze_jd(payload: AnalyzeJDRequest) -> AnalyzeJDResponse:
    analyzed = analyze_job_description(payload.job_description)

    db = SessionLocal()
    try:
        db.add(
            JobDescriptionRecord(
                raw_text=payload.job_description,
                role_title=analyzed["role_title"],
                must_have_skills=analyzed["must_have_skills"],
                good_to_have_skills=analyzed["good_to_have_skills"],
                keywords=analyzed["keywords"],
            )
        )
        db.commit()
    finally:
        db.close()

    return AnalyzeJDResponse(**analyzed)


@app.post("/search_candidates")
def search_candidates(payload: SearchCandidatesRequest) -> dict:
    candidates = search_github_candidates(payload.keywords, use_demo_data=payload.use_demo_data)
    return {"candidates": candidates}


@app.post("/rank_candidates", response_model=RankCandidatesResponse)
def rank_candidates(payload: RankCandidatesRequest) -> RankCandidatesResponse:
    candidates = [c.model_dump() for c in payload.candidates]
    ranked = score_candidates(payload.job_description, candidates)
    ranked = attach_explanations(payload.analyzed_jd.model_dump(), ranked)

    db = SessionLocal()
    try:
        for c in ranked:
            db.merge(
                CandidateRecord(
                    username=c["username"],
                    profile_url=c["profile_url"],
                    top_repositories=c["top_repositories"],
                    stars=c["stars"],
                    repo_descriptions=c["repo_descriptions"],
                    project_quality_score=c["project_quality_score"],
                    repo_activity_score=c["repo_activity_score"],
                    authenticity_score=c["authenticity_score"],
                    embedding_similarity=c["embedding_similarity"],
                    final_score=c["final_score"],
                    explanation=c.get("explanation", ""),
                )
            )
        db.commit()
    finally:
        db.close()

    return RankCandidatesResponse(ranked_candidates=[CandidateProfile(**c) for c in ranked])
