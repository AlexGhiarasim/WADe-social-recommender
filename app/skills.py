from rdflib import SKOS, Graph, Namespace

from app.wikidata import fetch_details

SKILL = Namespace("https://example.org/sor/skill/")

SKILLS_QUERY = """
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?skill ?label ?broader ?wikidata WHERE {
  ?skill a skos:Concept ; skos:prefLabel ?label .
  OPTIONAL { ?skill skos:broader/skos:prefLabel ?broader }
  OPTIONAL { ?skill skos:exactMatch ?wikidata }
}
"""


def list_skills(graph: Graph) -> list[dict]:
    skills: dict[str, dict] = {}
    for row in graph.query(SKILLS_QUERY):
        skill = skills.setdefault(
            str(row.skill),
            {
                "id": str(row.skill).rsplit("/", 1)[-1],
                "label": str(row.label),
                "broader": set(),
                "wikidata": str(row.wikidata) if row.wikidata else None,
            },
        )
        if row.broader:
            skill["broader"].add(str(row.broader))
    for skill in skills.values():
        skill["broader"] = sorted(skill["broader"])
    return sorted(skills.values(), key=lambda skill: skill["label"].casefold())


def describe_skill(skill_id: str, knowledge: Graph) -> Graph | None:
    skill = SKILL[skill_id]
    graph = Graph()
    graph.bind("schema", "https://schema.org/")
    graph.bind("wd", "http://www.wikidata.org/entity/")
    for triple in knowledge.triples((skill, None, None)):
        graph.add(triple)
    if not graph:
        return None
    if item := graph.value(skill, SKOS.exactMatch):
        graph += fetch_details(skill, item)
    return graph
