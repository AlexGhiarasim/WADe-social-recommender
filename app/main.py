from typing import Annotated

import httpx
from fastapi import FastAPI, HTTPException, Path, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StringConstraints
from rdflib import Graph

from app.github import fetch_profile
from app.profile import PERSON, profile_to_rdf
from app.recommender import load_graph, load_people, recommend
from app.skills import describe_skill, list_skills
from app.users import (
    get_user,
    open_users,
    save_feedback,
    save_preferences,
    save_profile,
)

app = FastAPI(title="SoR - Social Recommender", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
graph = load_graph()
users = open_users()

GitHubName = Annotated[str, Path(pattern=r"^[A-Za-z0-9-]{1,39}$")]
UserId = Annotated[str, Path(pattern=r"^github-[a-z0-9-]{1,39}$")]
Tag = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
GITHUB_ERRORS = {
    404: {"description": "GitHub user not found"},
    502: {"description": "GitHub is unavailable or refused the request"},
}


class Preferences(BaseModel):
    hobbies: list[Tag] = Field(default=[], max_length=30)
    aversions: list[Tag] = Field(default=[], max_length=30)


class Feedback(BaseModel):
    liked: bool


def import_github_profile(username: str) -> Graph:
    try:
        profile = fetch_profile(username)
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise HTTPException(404, "GitHub user not found") from error
        raise HTTPException(502, "GitHub refused the request") from error
    except httpx.RequestError as error:
        raise HTTPException(502, "GitHub is unavailable") from error
    return profile_to_rdf(profile, graph)


def find_user(user_id: str) -> dict:
    user = get_user(users, user_id, graph)
    if user is None:
        raise HTTPException(404, "User not found")
    return user


@app.get("/recommendations")
def get_recommendations(
    skill: Annotated[list[str], Query()] = [],
    country: Annotated[list[str], Query()] = [],
    hobby: Annotated[list[str], Query()] = [],
    aversion: Annotated[list[str], Query()] = [],
) -> list[dict]:
    """Recommend IT team members. Each parameter can be repeated."""
    return recommend(graph, skill, country, hobby, aversion)


@app.get("/skills")
def get_skills() -> list[dict]:
    """List the skills that can be used in recommendations."""
    return list_skills(graph)


@app.get(
    "/skills/{skill_id}",
    response_class=Response,
    responses={
        200: {"content": {"text/turtle": {}}},
        404: {"description": "Skill not found"},
        502: {"description": "Wikidata is unavailable or refused the request"},
    },
)
def get_skill(
    skill_id: Annotated[str, Path(pattern=r"^[a-z0-9-]{1,50}$")],
) -> Response:
    """Describe a skill in RDF, with details from Wikidata."""
    try:
        skill = describe_skill(skill_id, graph)
    except httpx.HTTPError as error:
        raise HTTPException(502, "Wikidata is unavailable") from error
    if skill is None:
        raise HTTPException(404, "Skill not found")
    return Response(skill.serialize(format="turtle"), media_type="text/turtle")


@app.get(
    "/profiles/github/{username}",
    response_class=Response,
    responses={200: {"content": {"text/turtle": {}}}, **GITHUB_ERRORS},
)
def get_github_profile(username: GitHubName) -> Response:
    """Build an RDF profile from a user's public GitHub data."""
    return Response(
        import_github_profile(username).serialize(format="turtle"),
        media_type="text/turtle",
    )


@app.post("/users/github/{username}", responses=GITHUB_ERRORS)
def save_github_user(username: GitHubName) -> dict:
    """Save or refresh a user from their public GitHub data."""
    return find_user(save_profile(users, import_github_profile(username)))


@app.get("/users/{user_id}", responses={404: {"description": "User not found"}})
def get_user_profile(user_id: UserId) -> dict:
    """Show a saved user."""
    return find_user(user_id)


@app.put(
    "/users/{user_id}/preferences", responses={404: {"description": "User not found"}}
)
def set_preferences(user_id: UserId, preferences: Preferences) -> dict:
    """Replace a user's hobbies and aversions."""
    find_user(user_id)
    save_preferences(users, user_id, preferences.hobbies, preferences.aversions)
    return find_user(user_id)


@app.get(
    "/users/{user_id}/recommendations",
    responses={404: {"description": "User not found"}},
)
def get_user_recommendations(
    user_id: UserId,
    skill: Annotated[list[str], Query()] = [],
    country: Annotated[list[str], Query()] = [],
) -> list[dict]:
    """Recommend people using a saved profile. Skills default to the user's own."""
    user = find_user(user_id)
    return recommend(
        graph,
        skill or user["skills"],
        country,
        user["hobbies"],
        user["aversions"],
        user["liked"],
        user["rejected"],
    )


@app.put(
    "/users/{user_id}/feedback/{person_id}",
    responses={404: {"description": "User or person not found"}},
)
def set_feedback(
    user_id: UserId,
    person_id: Annotated[str, Path(pattern=r"^[a-z0-9-]{1,50}$")],
    feedback: Feedback,
) -> dict:
    """Like or reject a recommended person."""
    find_user(user_id)
    if str(PERSON[person_id]) not in {person["id"] for person in load_people(graph)}:
        raise HTTPException(404, "Person not found")
    save_feedback(users, user_id, person_id, feedback.liked)
    return find_user(user_id)
