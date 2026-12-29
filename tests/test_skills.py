import httpx
from fastapi.testclient import TestClient
from rdflib import Graph

from app import skills
from app.main import app

client = TestClient(app)


def test_lists_skills_with_hierarchy_and_wikidata_link():
    response = client.get("/skills")
    assert response.status_code == 200
    skills = {skill["id"]: skill for skill in response.json()}
    assert skills["javascript"] == {
        "id": "javascript",
        "label": "JavaScript",
        "broader": ["Programming", "Web technologies"],
        "wikidata": "http://www.wikidata.org/entity/Q2005",
    }
    assert skills["devops"]["wikidata"] is None


def test_skill_details_combine_local_and_wikidata(monkeypatch):
    def details(skill, item):
        return Graph().parse(
            data=f'{skill.n3()} <https://schema.org/description> "A library" .',
            format="turtle",
        )

    monkeypatch.setattr(skills, "fetch_details", details)
    response = client.get("/skills/react")
    assert response.status_code == 200
    assert "A library" in response.text
    assert "React" in response.text


def test_skill_without_wikidata_link_uses_local_data(monkeypatch):
    monkeypatch.setattr(skills, "fetch_details", None)
    response = client.get("/skills/devops")
    assert response.status_code == 200
    assert "DevOps" in response.text


def test_unknown_skill_is_not_found():
    assert client.get("/skills/cooking").status_code == 404


def test_wikidata_failure_is_reported(monkeypatch):
    def fail(skill, item):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(skills, "fetch_details", fail)
    assert client.get("/skills/react").status_code == 502
