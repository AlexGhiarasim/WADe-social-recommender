import os

from rdflib import FOAF, RDF, Graph, Literal, URIRef
from rdflib.plugins.stores.sparqlstore import SPARQLUpdateStore

from app.profile import PERSON, SCHEMA, SOR
from app.skills import list_skills

PROFILE_PROPERTIES = [RDF.type, FOAF.name, FOAF.homepage, SCHEMA.address, SOR.hasSkill]
PREFERENCE_PROPERTIES = [FOAF.interest, SOR.dislikes]


def open_users() -> Graph:
    if url := os.getenv("USERS_URL"):
        return Graph(
            store=SPARQLUpdateStore(
                f"{url}/sparql",
                f"{url}/update",
                context_aware=False,
                auth=("admin", os.environ["FUSEKI_PASSWORD"]),
            )
        )
    return Graph()


def _replace(
    users: Graph, person: URIRef, properties: list[URIRef], new: Graph
) -> None:
    updates = [
        f"DELETE WHERE {{ {person.n3()} {property.n3()} ?value }}"
        for property in properties
    ]
    updates.append(f"INSERT DATA {{ {new.serialize(format='nt')} }}")
    users.update(" ;\n".join(updates))


def save_profile(users: Graph, profile: Graph) -> str:
    person = profile.value(predicate=RDF.type, object=FOAF.Person)
    _replace(users, person, PROFILE_PROPERTIES, profile)
    return person.removeprefix(PERSON)


def save_preferences(
    users: Graph, user_id: str, hobbies: list[str], aversions: list[str]
) -> None:
    person = PERSON[user_id]
    preferences = Graph()
    for hobby in hobbies:
        preferences.add((person, FOAF.interest, Literal(hobby)))
    for aversion in aversions:
        preferences.add((person, SOR.dislikes, Literal(aversion)))
    _replace(users, person, PREFERENCE_PROPERTIES, preferences)


def save_feedback(users: Graph, user_id: str, person_id: str, liked: bool) -> None:
    user, person = PERSON[user_id].n3(), PERSON[person_id].n3()
    old, new = SOR.rejectedPerson.n3(), SOR.likedPerson.n3()
    if not liked:
        old, new = new, old
    users.update(
        f"DELETE DATA {{ {user} {old} {person} }} ;\n"
        f"INSERT DATA {{ {user} {new} {person} }}"
    )


def get_user(users: Graph, user_id: str, knowledge: Graph) -> dict | None:
    person = PERSON[user_id]
    data = Graph()
    for triple in users.triples((person, None, None)):
        data.add(triple)
    if not data:
        return None
    skill_ids = {
        str(skill).rsplit("/", 1)[-1] for skill in data.objects(person, SOR.hasSkill)
    }
    return {
        "id": user_id,
        "name": str(data.value(person, FOAF.name)),
        "skills": [
            skill["label"]
            for skill in list_skills(knowledge)
            if skill["id"] in skill_ids
        ],
        "hobbies": sorted(map(str, data.objects(person, FOAF.interest))),
        "aversions": sorted(map(str, data.objects(person, SOR.dislikes))),
        "liked": sorted(map(str, data.objects(person, SOR.likedPerson))),
        "rejected": sorted(map(str, data.objects(person, SOR.rejectedPerson))),
    }
