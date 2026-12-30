import os

from rdflib import Graph
from rdflib.graph import DATASET_DEFAULT_GRAPH_ID
from rdflib.plugins.stores.sparqlstore import SPARQLUpdateStore


def open_users() -> Graph:
    if url := os.getenv("USERS_URL"):
        return Graph(
            store=SPARQLUpdateStore(
                f"{url}/sparql",
                f"{url}/update",
                auth=("admin", os.environ["FUSEKI_PASSWORD"]),
            ),
            identifier=DATASET_DEFAULT_GRAPH_ID,
        )
    return Graph()
