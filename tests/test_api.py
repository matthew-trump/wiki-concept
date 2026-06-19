import httpx
from fastapi.testclient import TestClient

import wiki_concept.api as api_module
from wiki_concept.api import app
from wiki_concept.models import ConceptLookupResult, SourcePage

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_lookup_endpoint(monkeypatch):
    calls = []

    async def fake_lookup_concept_async(
        source_lang,
        title,
        target_langs=None,
        client=None,
        include_all_langlinks=True,
    ):
        calls.append((source_lang, title, target_langs, include_all_langlinks))
        return ConceptLookupResult(
            source=SourcePage(lang=source_lang, input_title=title, resolved_title="Rakete"),
            wikidata_id="Q41291",
            matches={"en": "Rocket", "fr": "Fusée (astronautique)"},
            all_langlinks={},
        )

    monkeypatch.setattr(api_module, "lookup_concept_async", fake_lookup_concept_async)

    response = client.get(
        "/lookup",
        params={
            "source_lang": "de",
            "title": "Rakete",
            "targets": "EN,fr,en",
            "include_all_langlinks": "false",
        },
    )

    assert response.status_code == 200
    assert calls == [("de", "Rakete", ["en", "fr"], False)]
    assert response.json()["wikidata_id"] == "Q41291"
    assert response.json()["matches"] == {"en": "Rocket", "fr": "Fusée (astronautique)"}


def test_lookup_endpoint_rejects_invalid_targets():
    response = client.get(
        "/lookup",
        params={"source_lang": "de", "title": "Rakete", "targets": "en,not_valid"},
    )

    assert response.status_code == 400
    assert "Invalid language code" in response.json()["detail"]


def test_lookup_endpoint_reports_upstream_errors(monkeypatch):
    async def fake_lookup_concept_async(
        source_lang,
        title,
        target_langs=None,
        client=None,
        include_all_langlinks=True,
    ):
        raise httpx.ConnectError("DNS failure")

    monkeypatch.setattr(api_module, "lookup_concept_async", fake_lookup_concept_async)

    response = client.get("/lookup", params={"source_lang": "de", "title": "Rakete"})

    assert response.status_code == 502
    assert "Could not reach Wikipedia API" in response.json()["detail"]


def test_openapi_schema_includes_lookup_endpoint():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "WikiConcept API"
    assert "/lookup" in schema["paths"]
    assert "/health" in schema["paths"]
