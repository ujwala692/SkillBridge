"""Career data, input validation and skill gap analysis."""
import json

from config import BASE_DIR

CAREERS = json.loads((BASE_DIR / "data" / "careers.json").read_text(encoding="utf-8"))
LEVELS = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
ORDER = {"High": 0, "Medium": 1, "Low": 2}


def validate_profile(data):
    """Return a clean profile or raise ValueError with a readable message."""
    if not isinstance(data, dict):
        raise ValueError("Send a JSON object.")
    name, career = data.get("name", "Student"), data.get("career")
    skills, hours = data.get("skills", {}), data.get("hours", 10)
    if not isinstance(name, str) or not name.strip() or len(name) > 60:
        raise ValueError("Name must be 1 to 60 characters.")
    if not isinstance(career, str) or career not in CAREERS:
        raise ValueError("Choose a valid career.")
    if not isinstance(skills, dict):
        raise ValueError("Skills must be an object of skill and level.")
    if any(not isinstance(v, str) or v not in LEVELS for v in skills.values()):
        raise ValueError("Levels must be Beginner, Intermediate or Advanced.")
    if isinstance(hours, bool) or not isinstance(hours, int) or not 1 <= hours <= 80:
        raise ValueError("Weekly hours must be a whole number from 1 to 80.")
    return {"name": name.strip(), "career": career, "skills": skills, "hours": hours}


def analyze(career, skills):
    """Split required skills into mastered, partial and missing."""
    result = {"mastered": [], "partial": [], "missing": []}
    for req in sorted(CAREERS[career], key=lambda r: ORDER[r["priority"]]):
        current = LEVELS.get(skills.get(req["name"]), 0)
        group = "mastered" if current >= req["level"] else "partial" if current else "missing"
        result[group].append({**req, "current": current})
    return result
