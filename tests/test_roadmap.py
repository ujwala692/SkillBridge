import io
import json

import pytest

from services import ai_roadmap
from services.readiness import report

STUDENT = {"name": "A", "career": "Data Analyst", "skills": {}, "hours": 10}
WEEK = {"topic": "SQL", "resource": "r", "project": "p", "milestone": "m", "priority": "High", "hours": 5}


def reply(weeks):
    text = json.dumps({"weeks": weeks})
    body = {"candidates": [{"content": {"parts": [{"text": text}]}}]}
    return io.BytesIO(json.dumps(body).encode())


def run(monkeypatch, urlopen):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(ai_roadmap.urllib.request, "urlopen", urlopen)
    return ai_roadmap.generate(STUDENT, report(STUDENT))


def test_uses_valid_gemini_reply(monkeypatch):
    result = run(monkeypatch, lambda *a, **k: reply([dict(WEEK)]))
    assert result["source"] == "gemini" and result["weeks"][0]["week"] == 1


@pytest.mark.parametrize("weeks", [[], [{"topic": "x"}], [{**WEEK, "hours": 99}], "bad"])
def test_invalid_reply_falls_back(monkeypatch, weeks):
    assert run(monkeypatch, lambda *a, **k: reply(weeks))["source"] == "offline"


def test_network_failure_falls_back(monkeypatch):
    def fail(*args, **kwargs):
        raise OSError("offline")
    result = run(monkeypatch, fail)
    assert result["source"] == "offline"
    assert sum(w["hours"] for w in result["weeks"]) == report(STUDENT)["total_hours"]
