"""Explainable, deterministic readiness scoring."""
import math

from services.gap_analyzer import CAREERS, LEVELS, analyze

WEIGHTS = {"High": 3, "Medium": 2, "Low": 1}
HOURS_PER_LEVEL = 30  # planning estimate, not a measured figure


def score(career, skills):
    """Weighted share of required proficiency the student already has (0-100)."""
    required = CAREERS[career]
    total = sum(WEIGHTS[r["priority"]] for r in required)
    earned = sum(
        WEIGHTS[r["priority"]] * min(LEVELS.get(skills.get(r["name"]), 0), r["level"]) / r["level"]
        for r in required
    )
    return round(100 * earned / total)


def report(profile):
    """Score, gap groups and time estimate for a validated profile."""
    gaps = analyze(profile["career"], profile["skills"])
    hours = sum((g["level"] - g["current"]) * HOURS_PER_LEVEL for g in gaps["partial"] + gaps["missing"])
    return {
        "score": score(profile["career"], profile["skills"]),
        "gaps": gaps,
        "total_hours": hours,
        "weeks": math.ceil(hours / profile["hours"]),
    }


def simulate(profile, added):
    """Project the score if the added skills reach their required level."""
    required = {r["name"]: r["level"] for r in CAREERS[profile["career"]]}
    if not isinstance(added, list) or any(not isinstance(a, str) or a not in required for a in added):
        raise ValueError("Added skills must be a list of skills for this career.")
    names = {number: label for label, number in LEVELS.items()}
    future = dict(profile["skills"])
    for name in added:
        future[name] = names[max(required[name], LEVELS.get(future.get(name), 0))]
    before = score(profile["career"], profile["skills"])
    after = score(profile["career"], future)
    return {"current": before, "projected": after, "improvement": after - before}
