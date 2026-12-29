import httpx
import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)
PROFILE = {
    "username": "sample-user",
    "name": "Sample User",
    "url": "https://github.com/sample-user",
    "location": None,
    "tags": ["Python"],
}


def test_returns_profile_as_turtle(monkeypatch):
    monkeypatch.setattr(main, "fetch_profile", lambda username: PROFILE)
    response = client.get("/profiles/github/sample-user")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/turtle")
    assert "https://example.org/sor/skill/python" in response.text


@pytest.mark.parametrize(("github_status", "status"), [(404, 404), (403, 502)])
def test_translates_github_errors(monkeypatch, github_status, status):
    def fail(username):
        request = httpx.Request("GET", "https://api.github.com")
        response = httpx.Response(github_status, request=request)
        response.raise_for_status()

    monkeypatch.setattr(main, "fetch_profile", fail)
    assert client.get("/profiles/github/sample-user").status_code == status


def test_rejects_invalid_username():
    assert client.get("/profiles/github/not_valid").status_code == 422
