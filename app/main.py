from typing import Annotated

from fastapi import FastAPI, Query

from app.recommender import load_graph, recommend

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
