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
