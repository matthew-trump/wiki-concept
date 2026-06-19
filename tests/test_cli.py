import httpx
from typer.testing import CliRunner

import wiki_concept.cli as cli_module
from wiki_concept.cli import app
from wiki_concept.models import ConceptLookupResult, SourcePage

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Concept-aligned" in result.output


def test_cli_lookup_json(monkeypatch):
    calls = []

    def fake_lookup_concept(source_lang, title, target_langs=None, include_all_langlinks=True):
        calls.append((source_lang, title, target_langs, include_all_langlinks))
        return ConceptLookupResult(
            source=SourcePage(lang="de", input_title="Rakete", resolved_title="Rakete"),
            wikidata_id="Q41291",
            matches={"en": "Rocket", "fr": "Fusée (astronautique)"},
            all_langlinks={},
        )

    monkeypatch.setattr(cli_module, "lookup_concept", fake_lookup_concept)

    result = runner.invoke(
        app,
        ["lookup", "de", "Rakete", "--targets", "EN, fr,en", "--no-all-langlinks", "--json"],
    )

    assert result.exit_code == 0
    assert calls == [("de", "Rakete", ["en", "fr"], False)]
    assert '"wikidata_id": "Q41291"' in result.output
    assert '"en": "Rocket"' in result.output


def test_cli_lookup_table_output(monkeypatch):
    def fake_lookup_concept(source_lang, title, target_langs=None, include_all_langlinks=True):
        return ConceptLookupResult(
            source=SourcePage(lang=source_lang, input_title=title, resolved_title="Rakete"),
            wikidata_id="Q41291",
            matches={"en": "Rocket"},
            warnings=["No interlanguage link found for target language(s): fr."],
        )

    monkeypatch.setattr(cli_module, "lookup_concept", fake_lookup_concept)

    result = runner.invoke(app, ["lookup", "de", "Rakete", "--targets", "en,fr"])

    assert result.exit_code == 0
    assert "Source:" in result.output
    assert "Wikidata:" in result.output
    assert "Rocket" in result.output
    assert "Warning:" in result.output


def test_cli_rejects_invalid_target_language():
    result = runner.invoke(app, ["lookup", "de", "Rakete", "--targets", "en,not_valid"])

    assert result.exit_code == 2
    assert "Invalid language code" in result.output


def test_cli_reports_http_errors(monkeypatch):
    def fake_lookup_concept(source_lang, title, target_langs=None, include_all_langlinks=True):
        raise httpx.ConnectError("DNS failure")

    monkeypatch.setattr(cli_module, "lookup_concept", fake_lookup_concept)

    result = runner.invoke(app, ["lookup", "de", "Rakete"])

    assert result.exit_code == 1
    assert "Could not reach Wikipedia API" in result.output
    assert "Traceback" not in result.output
