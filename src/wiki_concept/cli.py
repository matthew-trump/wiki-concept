from __future__ import annotations

import json
import re

import httpx
import typer
from rich import box
from rich.console import Console
from rich.table import Table

from .resolver import lookup_concept

app = typer.Typer(help="Concept-aligned interlanguage lookup using Wikipedia.")
console = Console()
error_console = Console(stderr=True)
LANG_CODE_RE = re.compile(r"^[a-z][a-z0-9-]*$")


@app.callback()
def main() -> None:
    """Concept-aligned interlanguage lookup using Wikipedia."""


@app.command()
def lookup(
    source_lang: str = typer.Argument(..., help="Wikipedia source language code, e.g. de"),
    title: str = typer.Argument(..., help="Source Wikipedia title or term, e.g. Rakete"),
    targets: str | None = typer.Option(None, "--targets", "-t", help="Comma-separated target languages."),
    include_all_langlinks: bool = typer.Option(
        True,
        "--all-langlinks/--no-all-langlinks",
        help="Include the full interlanguage map in JSON output.",
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON output."),
) -> None:
    target_langs = parse_target_langs(targets)
    try:
        result = lookup_concept(source_lang, title, target_langs, include_all_langlinks)
    except httpx.HTTPStatusError as exc:
        error_console.print(
            f"[red]Error:[/red] Wikipedia API returned HTTP {exc.response.status_code}."
        )
        raise typer.Exit(code=1) from exc
    except httpx.HTTPError as exc:
        error_console.print(f"[red]Error:[/red] Could not reach Wikipedia API: {exc}")
        raise typer.Exit(code=1) from exc

    if json_output:
        console.print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))
        return

    console.print(f"[bold]Source:[/bold] {result.source.lang}:{result.source.resolved_title}")
    if result.wikidata_id:
        console.print(f"[bold]Wikidata:[/bold] {result.wikidata_id}")

    table = Table(title="Interlanguage Matches", box=box.SIMPLE)
    table.add_column("Language")
    table.add_column("Title")
    for lang, match_title in result.matches.items():
        table.add_row(lang, match_title)
    console.print(table)

    for warning in result.warnings:
        console.print(f"[yellow]Warning:[/yellow] {warning}")


def parse_target_langs(targets: str | None) -> list[str] | None:
    if targets is None:
        return None

    langs = []
    for raw_lang in targets.split(","):
        lang = raw_lang.strip().lower()
        if not lang:
            continue
        if not LANG_CODE_RE.match(lang):
            raise typer.BadParameter(
                f"Invalid language code '{raw_lang.strip()}'. Use Wikipedia language codes like en, fr, or be-tarask.",
                param_hint="--targets",
            )
        if lang not in langs:
            langs.append(lang)

    if not langs:
        raise typer.BadParameter("Provide at least one target language.", param_hint="--targets")

    return langs


if __name__ == "__main__":
    app()
