# SkillBridge
AI-powered personalised learning gap identifier.

## Problem and solution
Students finish courses without knowing which skills their target career still needs. SkillBridge compares skills with a career, explains a readiness score and builds a weekly roadmap.

## Features
Skill chips with levels, three careers, gap analysis with priorities, readiness ring, radar chart, Gemini roadmap with offline fallback, what-if simulator, time estimate, progress tracker.

## Pages
`/` home, `/profile` skill profile, `/dashboard` results. The profile stays in the browser tab (sessionStorage).

## Stack
Flask, HTML/CSS/JavaScript, Chart.js, Gemini API, localStorage, pytest, GitHub Actions.

```mermaid
flowchart LR
  UI[Browser] --> API[Flask API]
  API --> GAP[Gap analyzer] --> DATA[(careers.json)]
  API --> SCORE[Readiness]
  API --> AI[Roadmap] --> G[Gemini]
  AI --> OFF[Offline fallback]
```

## Run
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # optional: add GEMINI_API_KEY
python app.py                  # open http://127.0.0.1:5000
python -m pytest --cov=services --cov=app
```

## Scoring
Weights: High 3, Medium 2, Low 1. Each skill earns weight x min(current, required) / required. Score = earned / total x 100. Time estimate assumes 30 hours per level.

## API
POST body: `{"name","career","skills":{"SQL":"Beginner"},"hours":10}`. Errors return 400 `{"error"}`.

| Method | Path | Returns |
|---|---|---|
| GET | /api/careers | careers and required skills |
| POST | /api/profile | validated profile (201, not stored) |
| POST | /api/analyze | mastered, partial, missing |
| POST | /api/score | score, gaps, hours, weeks |
| POST | /api/roadmap | source and weekly plan |
| POST | /api/simulate | also takes `added`; current, projected, improvement |

## Sample
Demo student (HTML Advanced, CSS and JavaScript Intermediate, Python Beginner, Full Stack): 49%, 210 hours, 21 weeks. Adding SQL and Python: 81% (+32).

## Demo
Click **Try the demo student**, then select SQL and Python in the simulator.

## Future work
Mock interviews, saved accounts, more careers.
