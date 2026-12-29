import httpx
import pytest

from app.github import fetch_profile

USER = {
    "login": "sample-user",
    "name": None,
    "html_url": "https://github.com/sample-user",
    "location": "Iași, Romania",
}
REPOS = [
    {"fork": False, "language": "Python", "topics": ["semantic-web", "chess"]},
    {"fork": False, "language": None, "topics": []},
    {"fork": True, "language": "Java", "topics": ["docker"]},
]


def github_client(status=200):
    def handler(request):
        body = REPOS if request.url.path.endswith("/repos") else USER
        return httpx.Response(status, json=body)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_fetch_profile_collects_tags_from_own_repositories():
    assert fetch_profile("sample-user", github_client()) == {
        "username": "sample-user",
        "name": "sample-user",
        "url": "https://github.com/sample-user",
        "location": "Iași, Romania",
        "tags": ["Python", "chess", "semantic-web"],
    }


def test_fetch_profile_reports_missing_user():
    with pytest.raises(httpx.HTTPStatusError):
        fetch_profile("missing", github_client(404))
