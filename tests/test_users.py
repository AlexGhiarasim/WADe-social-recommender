import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)
USER = "/users/github-test-user"
PROFILE = {
    "username": "Test-User",
    "name": 'Test "User"',
    "url": "https://github.com/test-user",
    "location": "Iași",
    "tags": ["Python"],
}


@pytest.fixture(autouse=True)
def saved_user(monkeypatch):
    monkeypatch.setattr(main, "fetch_profile", lambda username: PROFILE)
    response = client.post("/users/github/Test-User")
    assert response.status_code == 200
    yield response.json()
    main.users.update(
        "DELETE WHERE { <https://example.org/sor/person/github-test-user> ?p ?o }"
    )


def test_saves_github_user(saved_user):
    assert saved_user == {
        "id": "github-test-user",
        "name": 'Test "User"',
        "skills": ["Python"],
        "hobbies": [],
        "aversions": [],
    }
    assert client.get(USER).json() == saved_user


def test_preferences_are_replaced_and_survive_a_new_import():
    client.put(f"{USER}/preferences", json={"hobbies": ["chess"]})
    preferences = {"hobbies": ['say "hi" } ;'], "aversions": ["sport"]}
    response = client.put(f"{USER}/preferences", json=preferences)
    assert response.json()["hobbies"] == ['say "hi" } ;']

    user = client.post("/users/github/Test-User").json()
    assert user["hobbies"] == ['say "hi" } ;']
    assert user["aversions"] == ["sport"]


def test_unknown_user_is_not_found():
    assert client.get("/users/github-nobody").status_code == 404
    response = client.put("/users/github-nobody/preferences", json={})
    assert response.status_code == 404


def test_recommendations_use_saved_profile():
    client.put(f"{USER}/preferences", json={"aversions": ["chess"]})
    people = client.get(f"{USER}/recommendations").json()
    assert [person["name"] for person in people] == ["Farah", "Dan"]
    assert people[1]["conflicts"] == ["chess"]

    people = client.get(f"{USER}/recommendations", params={"skill": "DevOps"}).json()
    assert [person["name"] for person in people] == ["Elena", "Greta"]
