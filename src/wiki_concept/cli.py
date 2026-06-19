from __future__ import annotations

import json

import typer
from rich.console import Console
from rich.table import Table

from .resolver import lookup_concept

app = typer.Typer(help="Concept-aligned interlanguage lookup using Wikipedia.")
console = Console()


@app.callback()
def main() -> None:
    """Concept-aligned interlanguage lookup using Wikipedia."""


@app.command()
def lookup(
    source_lang: str = typer.Argument(..., help="Wikipedia source language code, e.g. de"),
    title: str = typer.Argument(..., help="Source Wikipedia title or term, e.g. Rakete"),
    targets: str | None = typer.Option(None, "--targets", "-t", help="Comma-separated target languages."),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON output."),
) -> None:
    target_langs = [x.strip() for x in targets.split(",")] if targets else None
    result = lookup_concept(source_lang, title, target_langs)

    if json_output:
        console.print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))
        return

    console.print(f"[bold]Source:[/bold] {result.source.lang}:{result.source.resolved_title}")
    if result.wikidata_id:
        console.print(f"[bold]Wikidata:[/bold] {result.wikidata_id}")

    table = Table(title="Interlanguage Matches")
    table.add_column("Language")
    table.add_column("Title")
    for lang, match_title in result.matches.items():
        table.add_row(lang, match_title)
    console.print(table)

    for warning in result.warnings:
        console.print(f"[yellow]Warning:[/yellow] {warning}")


if __name__ == "__main__":
    app()
