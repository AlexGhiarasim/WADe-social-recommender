from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def names(**params):
    response = client.get("/recommendations", params=params)
    assert response.status_code == 200
    return [person["name"] for person in response.json()]


def test_ranks_by_skills_within_countries():
    assert names(
        skill=["Web technologies", "Open hardware"],
        country=["Romania", "Pakistan"],
    ) == ["Ana", "Bilal"]


def test_hobby_breaks_skill_tie():
    skills = ["Web technologies", "Open hardware"]
    assert names(skill=skills, hobby=["classical music"]) == [
        "Ana",
        "Chloe",
        "Bilal",
        "Dan",
    ]


def test_unknown_skill_returns_nothing():
    assert names(skill=["Cooking"]) == []


def test_specific_skill_matches_general_skill():
    assert names(skill=["DevOps"]) == ["Elena", "Greta"]


def test_conflicts_lower_the_score():
    assert names(skill=["Machine learning"]) == ["Dan", "Hamza"]
    assert names(skill=["Machine learning"], aversion=["chess"]) == ["Hamza", "Dan"]
    assert names(skill=["DevOps"], hobby=["politics"]) == ["Greta", "Elena"]
