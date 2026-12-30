"""Gemini roadmap generation with a validated, deterministic fallback."""
import http.client
import json
import logging
import os
import urllib.request

from services.readiness import HOURS_PER_LEVEL

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
TEXT_FIELDS = ("topic", "resource", "project", "milestone", "priority")


def fallback(profile, report):
    """Build a week-by-week plan from the gaps, highest priority first."""
    weeks = []
    for gap in report["gaps"]["partial"] + report["gaps"]["missing"]:
        remaining = (gap["level"] - gap["current"]) * HOURS_PER_LEVEL
        while remaining > 0:
            hours = min(remaining, profile["hours"])
            remaining -= hours
            weeks.append({
                "week": len(weeks) + 1, "topic": gap["name"], "hours": hours,
                "priority": gap["priority"], "resource": gap["resource"],
                "project": f"Build a small {gap['name']} project and push it to GitHub",
                "milestone": f"Explain your {gap['name']} work" if remaining == 0 else "Finish this week's practice",
            })
    return weeks


def validate(weeks, max_hours):
    """Reject AI output that does not match the expected shape."""
    if not isinstance(weeks, list) or not weeks:
        raise ValueError("Roadmap must be a non-empty list.")
    for number, week in enumerate(weeks, 1):
        if not isinstance(week, dict) or any(not isinstance(week.get(f), str) for f in TEXT_FIELDS):
            raise ValueError("Roadmap week has missing text fields.")
        hours = week.get("hours")
        if not isinstance(hours, (int, float)) or not 0 < hours <= max_hours:
            raise ValueError("Roadmap hours are invalid.")
        week["week"] = number
    return weeks


def ask_gemini(profile, report, key):
    """Call the Gemini REST API and return the parsed weeks."""
    gaps = report["gaps"]["partial"] + report["gaps"]["missing"]
    prompt = (
        "Create a learning roadmap of exactly 4 weeks. Return only JSON {\"weeks\": [...]} where each item has "
        "strings topic, resource, project, milestone, priority and number hours "
        f"(at most {profile['hours']}). Keep every string under 12 words. Data: "
        + json.dumps({"career": profile["career"],
                      "gaps": [[g["name"], g["priority"], g["current"], g["level"]] for g in gaps]})
    )
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    request = urllib.request.Request(
        URL.format(os.getenv("GEMINI_MODEL", "gemini-flash-latest")),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = json.load(response)
    return json.loads(payload["candidates"][0]["content"]["parts"][0]["text"])["weeks"]


def generate(profile, report):
    """Use Gemini when possible; otherwise return the offline plan."""
    key = os.getenv("GEMINI_API_KEY")
    if key and report["total_hours"]:
        try:
            return {"source": "gemini", "weeks": validate(ask_gemini(profile, report, key), profile["hours"])}
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as error:
            logging.warning("Gemini unavailable, using fallback: %s", type(error).__name__)
    return {"source": "offline", "weeks": fallback(profile, report)}
