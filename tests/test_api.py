import pytest

from app import create_app

GOOD = {"name": "A", "career": "Data Analyst", "skills": {}, "hours": 10}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return create_app().test_client()


def test_pages_and_careers(client):
    assert client.get("/").status_code == 200
    assert len(client.get("/api/careers").get_json()) == 3


@pytest.mark.parametrize("path,status", [("profile", 201), ("analyze", 200), ("score", 200), ("roadmap", 200), ("simulate", 200)])
def test_endpoints_succeed(client, path, status):
    assert client.post(f"/api/{path}", json=GOOD).status_code == status


@pytest.mark.parametrize("change", [
    {"career": "Pilot"}, {"career": []}, {"skills": {"SQL": "Expert"}}, {"skills": []},
    {"hours": 0}, {"hours": "ten"}, {"hours": True}, {"name": " "},
])
def test_invalid_input_returns_400(client, change):
    response = client.post("/api/score", json={**GOOD, **change})
    assert response.status_code == 400 and response.get_json()["error"]


def test_non_json_returns_400(client):
    assert client.post("/api/score", data="nope").status_code == 400


@pytest.mark.parametrize("path,marker", [("/", 'id="demo"'), ("/profile", 'id="chips"'), ("/dashboard", 'id="roadmap"')])
def test_each_page_renders(client, path, marker):
    response = client.get(path)
    assert response.status_code == 200 and marker in response.get_data(as_text=True)
