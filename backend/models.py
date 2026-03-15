from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field
from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./novahire.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class JobDescriptionRecord(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    raw_text = Column(Text, nullable=False)
    role_title = Column(String, nullable=False)
    must_have_skills = Column(JSON, nullable=False)
    good_to_have_skills = Column(JSON, nullable=False)
    keywords = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class CandidateRecord(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    profile_url = Column(String, nullable=False)
    top_repositories = Column(JSON, nullable=False)
    stars = Column(Integer, default=0)
    repo_descriptions = Column(JSON, nullable=False)
    project_quality_score = Column(Float, default=0)
    repo_activity_score = Column(Float, default=0)
    authenticity_score = Column(Float, default=0)
    embedding_similarity = Column(Float, default=0)
    final_score = Column(Float, default=0)
    explanation = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class AnalyzeJDRequest(BaseModel):
    job_description: str = Field(min_length=20)


class AnalyzeJDResponse(BaseModel):
    role_title: str
    must_have_skills: List[str]
    good_to_have_skills: List[str]
    keywords: List[str]


class SearchCandidatesRequest(BaseModel):
    keywords: List[str]
    use_demo_data: bool = True


class CandidateProfile(BaseModel):
    username: str
    profile_url: str
    top_repositories: List[str]
    stars: int
    repo_descriptions: List[str]
    project_quality_score: float = 0
    repo_activity_score: float = 0
    authenticity_score: float = 0
    embedding_similarity: float = 0
    final_score: float = 0
    explanation: Optional[str] = ""


class RankCandidatesRequest(BaseModel):
    job_description: str
    analyzed_jd: AnalyzeJDResponse
    candidates: List[CandidateProfile]


class RankCandidatesResponse(BaseModel):
    ranked_candidates: List[CandidateProfile]


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
