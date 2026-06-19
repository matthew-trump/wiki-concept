from __future__ import annotations

import asyncio

from .client import MediaWikiClient
from .models import ConceptLookupResult, SourcePage


async def lookup_concept_async(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
    client: MediaWikiClient | None = None,
    include_all_langlinks: bool = True,
) -> ConceptLookupResult:
    client = client or MediaWikiClient()
    data = await client.query_page(source_lang, title)
    query = data.get("query", {})

    pages = query.get("pages", [])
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
    pageprops = page.get("pageprops", {})
    wikidata_id = pageprops.get("wikibase_item")
    redirected_from = _redirected_from(query.get("redirects", []), resolved_title)
    is_disambiguation = "disambiguation" in pageprops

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
    if redirected_from:
        warnings.append(f"Redirected from {redirected_from} to {resolved_title}.")
    if is_disambiguation:
        warnings.append("Resolved page is a disambiguation page.")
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
            redirected_from=redirected_from,
            is_disambiguation=is_disambiguation,
        ),
        wikidata_id=wikidata_id,
        matches=matches,
        all_langlinks=langlinks if include_all_langlinks else {},
        warnings=warnings,
    )


def _redirected_from(redirects: list[dict], resolved_title: str | None) -> str | None:
    if not resolved_title:
        return None

    for redirect in redirects:
        if redirect.get("to") == resolved_title:
            return redirect.get("from")

    return None


def lookup_concept(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
    include_all_langlinks: bool = True,
) -> ConceptLookupResult:
    return asyncio.run(
        lookup_concept_async(
            source_lang,
            title,
            target_langs,
            include_all_langlinks=include_all_langlinks,
        )
    )
