from rdflib import FOAF, RDF, Graph, Literal, Namespace, URIRef

PERSON = Namespace("https://example.org/sor/person/")
SCHEMA = Namespace("https://schema.org/")
SOR = Namespace("https://example.org/sor/ontology#")

SKILLS_QUERY = """
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?skill ?label WHERE {
  ?skill a skos:Concept ; skos:prefLabel ?label .
}
"""


def _normalize(value: str) -> str:
    return value.casefold().replace("-", " ")


def profile_to_rdf(profile: dict, knowledge: Graph) -> Graph:
    graph = Graph()
    graph.bind("foaf", FOAF)
    graph.bind("schema", SCHEMA)
    graph.bind("sor", SOR)

    person = PERSON[f"github-{profile['username'].lower()}"]
    graph.add((person, RDF.type, FOAF.Person))
    graph.add((person, FOAF.name, Literal(profile["name"])))
    graph.add((person, FOAF.homepage, URIRef(profile["url"])))
    if profile["location"]:
        graph.add((person, SCHEMA.address, Literal(profile["location"])))

    tags = {_normalize(tag) for tag in profile["tags"]}
    for row in knowledge.query(SKILLS_QUERY):
        if _normalize(str(row.label)) in tags:
            graph.add((person, SOR.hasSkill, row.skill))
    return graph
