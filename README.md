# SoR: Social Recommender

A Web application that recommends people for an IT team from an RDF knowledge
graph, using skills, location and hobbies. Developed for the Web Application
Development (WADe) course at the Faculty of Computer Science, Iași.

## Current state

- A small ontology and fictional sample data in `data/`
- A FastAPI service that queries the graph with SPARQL and ranks people
- Skill hierarchy: someone who knows React also matches "Web technologies"

## Planned

- Apache Jena Fuseki as RDF store and public SPARQL endpoint
- Profile import from GitHub, enrichment from Wikidata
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

## Test

```powershell
.venv\Scripts\python -m pytest
```

## License

Code: [MIT](LICENSE). Data in `data/`:
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
