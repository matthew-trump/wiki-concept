from wiki_concept.models import ConceptLookupResult, SourcePage


def test_result_model():
    result = ConceptLookupResult(
        source=SourcePage(lang="de", input_title="Rakete", resolved_title="Rakete"),
        wikidata_id="Q41291",
        matches={"en": "Rocket"},
    )
    assert result.source.lang == "de"
    assert result.matches["en"] == "Rocket"
