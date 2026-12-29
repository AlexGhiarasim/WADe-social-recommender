from typing import Annotated

import httpx
from fastapi import FastAPI, HTTPException, Path, Query, Response

from app.github import fetch_profile
from app.profile import profile_to_rdf
from app.recommender import load_graph, recommend
from app.skills import list_skills

app = FastAPI(title="SoR - Social Recommender", version="0.1.0")
graph = load_graph()


@app.get("/recommendations")
def get_recommendations(
    skill: Annotated[list[str], Query()] = [],
    country: Annotated[list[str], Query()] = [],
    hobby: Annotated[list[str], Query()] = [],
) -> list[dict]:
    """Recommend IT team members. Each parameter can be repeated."""
    return recommend(graph, skill, country, hobby)


@app.get("/skills")
def get_skills() -> list[dict]:
    """List the skills that can be used in recommendations."""
    return list_skills(graph)


@app.get(
    "/profiles/github/{username}",
    response_class=Response,
    responses={
        200: {"content": {"text/turtle": {}}},
        404: {"description": "GitHub user not found"},
        502: {"description": "GitHub is unavailable or refused the request"},
    },
)
def get_github_profile(
    username: Annotated[str, Path(pattern=r"^[A-Za-z0-9-]{1,39}$")],
) -> Response:
    """Build an RDF profile from a user's public GitHub data."""
    try:
        profile = fetch_profile(username)
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise HTTPException(404, "GitHub user not found") from error
        raise HTTPException(502, "GitHub refused the request") from error
    except httpx.RequestError as error:
        raise HTTPException(502, "GitHub is unavailable") from error
    return Response(
        profile_to_rdf(profile, graph).serialize(format="turtle"),
        media_type="text/turtle",
    )
