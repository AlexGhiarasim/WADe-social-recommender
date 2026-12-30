# SoR: Social Recommender

A Web application that recommends people for an IT team from an RDF knowledge
graph, using skills, location and hobbies. Developed for the Web Application
Development (WADe) course at the Faculty of Computer Science, Iași.

## Current state

- A small ontology and fictional sample data in `data/`
- A FastAPI service that queries the graph with SPARQL and ranks people
- Apache Jena Fuseki with a read-only SPARQL endpoint
- GitHub import that turns a public profile into RDF
- Skill details from Wikidata, returned as RDF
- Saved users with hobbies, aversions, likes and rejections
- Recommendations that improve from user feedback
- Skill hierarchy: someone who knows React also matches "Web technologies"

## Planned

- Web interface with RDFa, schema.org and QR codes
- SHACL validation and cloud deployment

## Run (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

API documentation: <http://localhost:8000/docs>

Example: <http://localhost:8000/recommendations?skill=Web%20technologies&country=Romania>

Skill details as RDF: <http://localhost:8000/skills/react>

GitHub profile as RDF: <http://localhost:8000/profiles/github/reactjs>

## Personal recommendations

1. `POST /users/github/{username}` saves a user from GitHub
2. `PUT /users/{user_id}/preferences` sets hobbies and aversions
3. `GET /users/{user_id}/recommendations` ranks people for that user
4. `PUT /users/{user_id}/feedback/{person_id}` likes or rejects a person

Score = matched skills + 0.25 × matched hobbies − 0.5 × conflicts + learned.
The learned part goes up when a person shares skills and hobbies with people
the user liked, and down for people they rejected.

## Run with Fuseki

Requires Docker. Choose your own `FUSEKI_PASSWORD` in `.env` before the first start.

```powershell
Copy-Item .env.example .env
docker compose up -d
.venv\Scripts\python -m uvicorn app.main:app --reload --env-file .env
```

SPARQL endpoint: <http://127.0.0.1:3030/sor/sparql>

The `users` dataset stores user profiles and needs the password.

Without `SPARQL_URL`, the app reads the files in `data/` directly.
Without `USERS_URL`, user data is kept in memory until the app stops.
After changing those files, run `docker compose restart`.

## Test

```powershell
.venv\Scripts\python -m pytest
```

## License

Code: [MIT](LICENSE). Data in `data/`:
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
