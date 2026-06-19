from __future__ import annotations

import asyncio

from .client import MediaWikiClient
from .models import ConceptLookupResult, SourcePage


async def lookup_concept_async(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
    client: MediaWikiClient | None = None,
) -> ConceptLookupResult:
    client = client or MediaWikiClient()
    data = await client.query_page(source_lang, title)

    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return ConceptLookupResult(
            source=SourcePage(lang=source_lang, input_title=title),
            warnings=["No page returned by MediaWiki API."],
        )

    page = pages[0]
    if page.get("missing"):
        return ConceptLookupResult(
            source=SourcePage(lang=source_lang, input_title=title),
            warnings=["Page not found."],
        )

    resolved_title = page.get("title")
    page_id = page.get("pageid")
    wikidata_id = page.get("pageprops", {}).get("wikibase_item")

    langlinks = {
        item["lang"]: item["title"]
        for item in page.get("langlinks", [])
        if "lang" in item and "title" in item
    }

    if target_langs:
        matches = {lang: langlinks[lang] for lang in target_langs if lang in langlinks}
        missing = [lang for lang in target_langs if lang not in langlinks]
    else:
        matches = langlinks
        missing = []

    warnings = []
    if missing:
        warnings.append(f"No interlanguage link found for target language(s): {', '.join(missing)}.")
    if not wikidata_id:
        warnings.append("No Wikidata item found in pageprops.")

    return ConceptLookupResult(
        source=SourcePage(
            lang=source_lang,
            input_title=title,
            resolved_title=resolved_title,
            page_id=page_id,
        ),
        wikidata_id=wikidata_id,
        matches=matches,
        all_langlinks=langlinks,
        warnings=warnings,
    )


def lookup_concept(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
) -> ConceptLookupResult:
    return asyncio.run(lookup_concept_async(source_lang, title, target_langs))
