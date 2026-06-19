import pytest

from wiki_concept.models import ConceptLookupResult, SourcePage
from wiki_concept.resolver import lookup_concept_async


class StubClient:
    def __init__(self, response):
        self.response = response
        self.calls = []

    async def query_page(self, lang: str, title: str):
        self.calls.append((lang, title))
        return self.response


def test_result_model():
    result = ConceptLookupResult(
        source=SourcePage(lang="de", input_title="Rakete", resolved_title="Rakete"),
        wikidata_id="Q41291",
        matches={"en": "Rocket"},
    )
    assert result.source.lang == "de"
    assert result.matches["en"] == "Rocket"
    assert result.source.redirected_from is None
    assert result.source.is_disambiguation is False


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_lookup_concept_filters_target_languages():
    client = StubClient(
        {
            "query": {
                "pages": [
                    {
                        "pageid": 14907,
                        "title": "Rakete",
                        "pageprops": {"wikibase_item": "Q41291"},
                        "langlinks": [
                            {"lang": "en", "title": "Rocket"},
                            {"lang": "fr", "title": "Fusée (astronautique)"},
                            {"lang": "es", "title": "Cohete"},
                            {"lang": "ru", "title": "Ракета"},
                            {"lang": "it", "title": "Razzo"},
                        ],
                    }
                ]
            }
        }
    )

    result = await lookup_concept_async("de", "Rakete", ["en", "fr", "es", "ru"], client)

    assert client.calls == [("de", "Rakete")]
    assert result.source.resolved_title == "Rakete"
    assert result.source.page_id == 14907
    assert result.wikidata_id == "Q41291"
    assert result.matches == {
        "en": "Rocket",
        "fr": "Fusée (astronautique)",
        "es": "Cohete",
        "ru": "Ракета",
    }
    assert result.all_langlinks["it"] == "Razzo"
    assert result.warnings == []


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("source_lang", "title", "expected"),
    [
        ("fr", "Fusée", {"de": "Rakete", "en": "Rocket", "es": "Cohete"}),
        ("en", "Rocket", {"de": "Rakete", "fr": "Fusée (astronautique)", "es": "Cohete"}),
    ],
)
async def test_lookup_concept_for_planned_validation_terms(source_lang, title, expected):
    client = StubClient(
        {
            "query": {
                "pages": [
                    {
                        "pageid": 1,
                        "title": title,
                        "pageprops": {"wikibase_item": "Q41291"},
                        "langlinks": [
                            {"lang": lang, "title": linked_title}
                            for lang, linked_title in expected.items()
                        ],
                    }
                ]
            }
        }
    )

    result = await lookup_concept_async(source_lang, title, list(expected), client)

    assert result.source.lang == source_lang
    assert result.source.input_title == title
    assert result.wikidata_id == "Q41291"
    assert result.matches == expected
    assert result.warnings == []


@pytest.mark.anyio
async def test_lookup_concept_warns_for_missing_target_languages():
    client = StubClient(
        {
            "query": {
                "pages": [
                    {
                        "title": "Rakete",
                        "pageprops": {"wikibase_item": "Q41291"},
                        "langlinks": [{"lang": "en", "title": "Rocket"}],
                    }
                ]
            }
        }
    )

    result = await lookup_concept_async("de", "Rakete", ["en", "fr"], client)

    assert result.matches == {"en": "Rocket"}
    assert result.warnings == ["No interlanguage link found for target language(s): fr."]


@pytest.mark.anyio
async def test_lookup_concept_handles_missing_page():
    client = StubClient({"query": {"pages": [{"title": "Not-a-page", "missing": True}]}})

    result = await lookup_concept_async("en", "Not-a-page", ["de"], client)

    assert result.source == SourcePage(lang="en", input_title="Not-a-page")
    assert result.matches == {}
    assert result.warnings == ["Page not found."]


@pytest.mark.anyio
async def test_lookup_concept_records_redirects():
    client = StubClient(
        {
            "query": {
                "redirects": [{"from": "Rockets", "to": "Rocket"}],
                "pages": [
                    {
                        "pageid": 25666,
                        "title": "Rocket",
                        "pageprops": {"wikibase_item": "Q41291"},
                        "langlinks": [{"lang": "de", "title": "Rakete"}],
                    }
                ],
            }
        }
    )

    result = await lookup_concept_async("en", "Rockets", ["de"], client)

    assert result.source.input_title == "Rockets"
    assert result.source.resolved_title == "Rocket"
    assert result.source.redirected_from == "Rockets"
    assert result.matches == {"de": "Rakete"}
    assert result.warnings == ["Redirected from Rockets to Rocket."]


@pytest.mark.anyio
async def test_lookup_concept_detects_disambiguation_pages():
    client = StubClient(
        {
            "query": {
                "pages": [
                    {
                        "pageid": 19020,
                        "title": "Mercury",
                        "pageprops": {
                            "disambiguation": "",
                            "wikibase_item": "Q15222213",
                        },
                        "langlinks": [{"lang": "de", "title": "Mercury"}],
                    }
                ]
            }
        }
    )

    result = await lookup_concept_async("en", "Mercury", ["de"], client)

    assert result.source.is_disambiguation is True
    assert result.wikidata_id == "Q15222213"
    assert result.matches == {"de": "Mercury"}
    assert result.warnings == ["Resolved page is a disambiguation page."]


@pytest.mark.anyio
async def test_lookup_concept_can_omit_all_langlinks():
    client = StubClient(
        {
            "query": {
                "pages": [
                    {
                        "pageid": 14907,
                        "title": "Rakete",
                        "pageprops": {"wikibase_item": "Q41291"},
                        "langlinks": [
                            {"lang": "en", "title": "Rocket"},
                            {"lang": "fr", "title": "Fusée (astronautique)"},
                        ],
                    }
                ]
            }
        }
    )

    result = await lookup_concept_async(
        "de",
        "Rakete",
        ["en"],
        client,
        include_all_langlinks=False,
    )

    assert result.matches == {"en": "Rocket"}
    assert result.all_langlinks == {}
