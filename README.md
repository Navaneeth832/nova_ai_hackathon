# NovaHire – AI Internship Candidate Matching System

NovaHire is an MVP web app that helps recruiters paste a job description, auto-extract requirements, discover GitHub candidates, and rank them using semantic + proof-of-work signals.

## Repository Structure

```text
backend/
  app.py
  jd_analyzer.py
  github_search.py
  scoring_engine.py
  explanation_generator.py
  models.py
frontend/
  components/CandidateCard.js
  pages/index.js
  pages/_app.js
  styles/globals.css
  package.json
  next.config.js
  tailwind.config.js
  postcss.config.js
data/
  sample_internships.json
requirements.txt
package.json
README.md
```

## Features

- `POST /analyze_jd` extracts:
  - role title
  - must-have skills
  - good-to-have skills
  - keywords
- `POST /search_candidates` uses keywords to retrieve candidates from demo dataset or GitHub API.
- `POST /rank_candidates` computes:
  - project quality score
  - repo activity score
  - authenticity score
  - embedding similarity
  - final score:

```text
FinalScore =
0.55 * embedding_similarity +
0.25 * project_quality_score +
0.15 * repo_activity_score +
0.05 * authenticity_score
```

- Candidate explanations include:
  - why candidate matches
  - key supporting repos
  - missing must-have skills

## Installation

### 1) Backend setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Frontend setup

```bash
cd frontend
npm install
cd ..
```

## Running locally

### Start backend (FastAPI + Uvicorn)

```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Start frontend (Next.js)

```bash
cd frontend
npm run dev
```

Open: `http://localhost:3000`

## GitHub API key setup (optional for live search)

Set a token if you want live GitHub lookup instead of demo data:

```bash
export GITHUB_TOKEN="your_github_personal_access_token"
```

Then call `/search_candidates` with `use_demo_data: false`.

## Example API requests / responses

### `POST /analyze_jd`

Request:

```json
{
  "job_description": "We are hiring a full-stack intern with strong Python, React, SQL and API development skills. Experience with FastAPI and Docker is preferred."
}
```

Response:

```json
{
  "role_title": "Full-Stack Intern",
  "must_have_skills": ["api", "python", "react", "sql"],
  "good_to_have_skills": ["docker", "fastapi"],
  "keywords": ["full-stack", "python", "react", "sql", "api", "fastapi", "docker"]
}
```

### `POST /search_candidates`

Request:

```json
{
  "keywords": ["python", "fastapi", "react", "sql"],
  "use_demo_data": true
}
```

Response (truncated):

```json
{
  "candidates": [
    {
      "username": "candidate1",
      "profile_url": "https://github.com/candidate1",
      "top_repositories": ["project-1-1", "project-1-2", "project-1-3"],
      "stars": 173,
      "repo_descriptions": ["Built an app using ..."]
    }
  ]
}
```

### `POST /rank_candidates`

Request fields:
- `job_description`
- `analyzed_jd` (from `/analyze_jd`)
- `candidates` (from `/search_candidates`)

Response (truncated):

```json
{
  "ranked_candidates": [
    {
      "username": "candidate9",
      "final_score": 84.31,
      "embedding_similarity": 78.22,
      "project_quality_score": 88.11,
      "repo_activity_score": 79.44,
      "authenticity_score": 73.33,
      "explanation": "candidate9 is a strong match because ..."
    }
  ]
}
```

## Demo dataset

- `data/sample_internships.json` contains:
  - 20 internship job descriptions
  - 30 GitHub-style candidate profiles

