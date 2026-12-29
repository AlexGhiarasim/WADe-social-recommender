from fastapi.testclient import TestClient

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
