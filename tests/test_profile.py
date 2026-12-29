from rdflib import FOAF, Literal

from app.profile import PERSON, SCHEMA, SOR, profile_to_rdf
from app.recommender import load_graph

PROFILE = {
    "username": "Sample-User",
    "name": "Sample User",
    "url": "https://github.com/sample-user",
    "location": "Iași, Romania",
    "tags": ["Python", "chess", "semantic-web"],
}


def test_profile_becomes_person_with_known_skills():
    graph = profile_to_rdf(PROFILE, load_graph())
    person = PERSON["github-sample-user"]

    assert graph.value(person, FOAF.name) == Literal("Sample User")
    assert graph.value(person, SCHEMA.address) == Literal("Iași, Romania")
    skills = {str(skill).rsplit("/", 1)[-1] for skill in graph.objects(person, SOR.hasSkill)}
    assert skills == {"python", "semantic-web"}


def test_profile_without_location_has_no_address():
    graph = profile_to_rdf({**PROFILE, "location": None}, load_graph())
    assert graph.value(PERSON["github-sample-user"], SCHEMA.address) is None
