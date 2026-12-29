import httpx
import pytest
from rdflib import Literal, URIRef

from app.wikidata import fetch_details

SKILL = URIRef("https://example.org/sor/skill/react")
ITEM = URIRef("http://www.wikidata.org/entity/Q19399674")
DESCRIPTION = URIRef("https://schema.org/description")


def test_fetch_details_queries_item_and_parses_rdf():
    def handler(request):
        assert SKILL.n3() in request.url.params["query"]
        assert ITEM.n3() in request.url.params["query"]
        return httpx.Response(200, text=f'{SKILL.n3()} {DESCRIPTION.n3()} "A library"@en .')

    client = httpx.Client(transport=httpx.MockTransport(handler))
    graph = fetch_details(SKILL, ITEM, client)
    assert graph.value(SKILL, DESCRIPTION) == Literal("A library", lang="en")


def test_fetch_details_reports_errors():
    transport = httpx.MockTransport(lambda request: httpx.Response(429))
    with pytest.raises(httpx.HTTPStatusError):
        fetch_details(SKILL, ITEM, httpx.Client(transport=transport))


def test_fetch_details_requests_each_skill_once():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, text="")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    fetch_details(SKILL, ITEM, client)
    fetch_details(SKILL, ITEM, client)
    assert len(requests) == 1
