from functools import lru_cache

import httpx
from rdflib import Graph, URIRef

ENDPOINT = "https://query.wikidata.org/sparql"
HEADERS = {
    "Accept": "text/turtle",
    "User-Agent": (
        "SocialRecommenderBot/0.1 "
        "(https://github.com/AlexGhiarasim/WADe-social-recommender)"
    ),
}

DETAILS_QUERY = """
PREFIX sdo: <https://schema.org/>

CONSTRUCT {
  ?skill sdo:description ?description ;
         sdo:url ?website ;
         sdo:logo ?logo ;
         skos:related ?related .
  ?related rdfs:label ?relatedLabel .
} WHERE {
  VALUES (?skill ?item) { (%s %s) }
  {
    ?item schema:description ?description .
    FILTER(LANG(?description) = "en")
  } UNION {
    ?item wdt:P856 ?website .
  } UNION {
    ?item wdt:P154 ?logo .
  } UNION {
    ?item wdt:P277|wdt:P737 ?related .
    ?related rdfs:label ?relatedLabel .
    FILTER(?related != ?item && LANG(?relatedLabel) = "en")
  }
}
"""


@lru_cache(maxsize=256)
def fetch_details(
    skill: URIRef, item: URIRef, client: httpx.Client | None = None
) -> Graph:
    with client or httpx.Client(timeout=20) as session:
        response = session.get(
            ENDPOINT,
            params={"query": DETAILS_QUERY % (skill.n3(), item.n3())},
            headers=HEADERS,
        )
        response.raise_for_status()
    return Graph().parse(data=response.text, format="turtle")
