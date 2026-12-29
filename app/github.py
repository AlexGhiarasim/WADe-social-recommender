import httpx

API_URL = "https://api.github.com"


def fetch_profile(username: str, client: httpx.Client | None = None) -> dict:
    client = client or httpx.Client(timeout=10)
    with client:
        user = client.get(f"{API_URL}/users/{username}")
        user.raise_for_status()
        repos = client.get(
            f"{API_URL}/users/{username}/repos",
            params={"per_page": 100, "sort": "pushed"},
        )
        repos.raise_for_status()

    data = user.json()
    tags = set()
    for repo in repos.json():
        if repo["fork"]:
            continue
        if repo["language"]:
            tags.add(repo["language"])
        tags.update(repo["topics"])

    return {
        "username": data["login"],
        "name": data["name"] or data["login"],
        "url": data["html_url"],
        "location": data["location"],
        "tags": sorted(tags),
    }
