import pytest

from services.gap_analyzer import CAREERS
from services.readiness import report, score, simulate

DEMO = {"HTML": "Advanced", "CSS": "Intermediate", "JavaScript": "Intermediate", "Python": "Beginner"}
STUDENT = {"name": "A", "career": "Full Stack Developer", "skills": DEMO, "hours": 10}


def test_empty_profile_scores_zero():
    assert score("Data Analyst", {}) == 0


@pytest.mark.parametrize("career", CAREERS)
def test_fully_qualified_scores_100(career):
    skills = {r["name"]: "Advanced" for r in CAREERS[career]}
    assert score(career, skills) == 100
    assert report({**STUDENT, "career": career, "skills": skills})["weeks"] == 0


def test_demo_score_and_estimate():
    # earned: 2 + 4/3 + 2 + 1.5 = 6.83 of 14
    result = report(STUDENT)
    assert result["score"] == 49
    assert (result["total_hours"], result["weeks"]) == (210, 21)


def test_simulation_adds_skills():
    result = simulate(STUDENT, ["SQL", "Python"])
    assert result == {"current": 49, "projected": 81, "improvement": 32}


@pytest.mark.parametrize("added", ["SQL", ["Cooking"], [1]])
def test_simulation_rejects_bad_input(added):
    with pytest.raises(ValueError):
        simulate(STUDENT, added)
