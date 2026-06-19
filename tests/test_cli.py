from typer.testing import CliRunner

from wiki_concept.cli import app

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Concept-aligned" in result.output
