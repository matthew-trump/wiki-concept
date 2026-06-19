import pytest

from wiki_concept.client import MediaWikiClient


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_mediawiki_client_queries_page(httpx_mock):
    payload = {"query": {"pages": []}}
    httpx_mock.add_response(
        method="GET",
        url="https://de.wikipedia.org/w/api.php",
        match_params={
            "action": "query",
            "format": "json",
            "formatversion": "2",
            "redirects": "1",
            "prop": "langlinks|pageprops",
            "lllimit": "max",
            "titles": "Rakete",
        },
        json=payload,
    )

    client = MediaWikiClient(timeout=1.0, user_agent="wiki-concept-test")
    data = await client.query_page("de", "Rakete")

    request = httpx_mock.get_request()
    assert data == payload
    assert request is not None
    assert request.headers["user-agent"] == "wiki-concept-test"
