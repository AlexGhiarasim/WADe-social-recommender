"""Content-based recommendations over the RDF knowledge graph."""

import os
from collections import Counter
from pathlib import Path

from rdflib import Graph
from rdflib.plugins.stores.sparqlstore import SPARQLStore

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Skills include every broader skill, e.g. React implies Web technologies.
PEOPLE_QUERY = """
PREFIX sor: <https://example.org/sor/ontology#>
PREFIX foaf: <http://xmlns.com/foaf/0.1/>
PREFIX schema: <https://schema.org/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?person ?name ?country ?skill ?hobby ?aversion WHERE {
  ?person a foaf:Person ; foaf:name ?name ; schema:addressCountry ?country .
  OPTIONAL { ?person sor:hasSkill/skos:broader*/skos:prefLabel ?skill }
  OPTIONAL { ?person foaf:interest ?hobby }
  OPTIONAL { ?person sor:dislikes ?aversion }
}
"""

SKILL_WEIGHT = 1.0
HOBBY_WEIGHT = 0.25
CONFLICT_WEIGHT = -0.5
LEARNED_WEIGHT = 1.0


def load_graph() -> Graph:
    if url := os.getenv("SPARQL_URL"):
        return Graph(store=SPARQLStore(url))
    graph = Graph()
    for path in sorted(DATA_DIR.glob("*.ttl")):
        graph.parse(path)
    return graph


def load_people(graph: Graph) -> list[dict]:
    people: dict[str, dict] = {}
    for row in graph.query(PEOPLE_QUERY):
        person = people.setdefault(
            str(row.person),
            {
                "id": str(row.person),
                "name": str(row.name),
                "country": str(row.country),
                "skills": set(),
                "hobbies": set(),
                "aversions": set(),
            },
        )
        if row.skill:
            person["skills"].add(str(row.skill))
        if row.hobby:
            person["hobbies"].add(str(row.hobby))
        if row.aversion:
            person["aversions"].add(str(row.aversion))
    return list(people.values())


def _matches(wanted: list[str], available: set[str]) -> list[str]:
    requested = {value.casefold() for value in wanted}
    return sorted(value for value in available if value.casefold() in requested)


def _learn_tag_weights(
    people: list[dict], liked: list[str], rejected: list[str]
) -> dict[str, float]:
    """Score tags from -1 to 1 by how often they appear in liked people."""
    likes: Counter[str] = Counter()
    rejections: Counter[str] = Counter()
    for person in people:
        tags = person["skills"] | person["hobbies"]
        if person["id"] in liked:
            likes.update(tags)
        elif person["id"] in rejected:
            rejections.update(tags)
    return {
        tag: (likes[tag] - rejections[tag]) / (likes[tag] + rejections[tag] + 1)
        for tag in likes | rejections
    }


def recommend(
    graph: Graph,
    skills: list[str],
    countries: list[str],
    hobbies: list[str],
    aversions: list[str],
    liked: list[str] = [],
    rejected: list[str] = [],
) -> list[dict]:
    """Rank people by matches, minus conflicts, adjusted by feedback."""
    allowed = {country.casefold() for country in countries}
    people = load_people(graph)
    weights = _learn_tag_weights(people, liked, rejected)
    results = []
    for person in people:
        if person["id"] in rejected:
            continue
        if allowed and person["country"].casefold() not in allowed:
            continue
        matched_skills = _matches(skills, person["skills"])
        matched_hobbies = _matches(hobbies, person["hobbies"])
        if (skills or hobbies) and not (matched_skills or matched_hobbies):
            continue
        conflicts = sorted(
            _matches(aversions, person["hobbies"])
            + _matches(hobbies, person["aversions"])
        )
        tags = person["skills"] | person["hobbies"]
        learned = sum(weights.get(tag, 0) for tag in tags) / max(len(tags), 1)
        score = (
            SKILL_WEIGHT * len(matched_skills)
            + HOBBY_WEIGHT * len(matched_hobbies)
            + CONFLICT_WEIGHT * len(conflicts)
            + LEARNED_WEIGHT * learned
        )
        results.append(
            {
                "id": person["id"],
                "name": person["name"],
                "country": person["country"],
                "score": round(score, 3),
                "learned": round(learned, 3),
                "matched_skills": matched_skills,
                "matched_hobbies": matched_hobbies,
                "conflicts": conflicts,
            }
        )
    return sorted(results, key=lambda item: (-item["score"], item["name"]))
