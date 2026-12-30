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
- Skill hierarchy: someone who knows React also matches "Web technologies"

## Planned

- Recommendations that improve from user feedback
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
