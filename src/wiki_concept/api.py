from __future__ import annotations

import httpx
from fastapi import FastAPI, HTTPException, Query

from .models import ConceptLookupResult
from .resolver import lookup_concept_async
from .targets import TargetLanguageError, parse_target_langs

app = FastAPI(
    title="WikiConcept API",
    version="0.1.0",
    description="Concept-aligned interlanguage lookup using Wikipedia and Wikidata.",
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/lookup", response_model=ConceptLookupResult)
async def lookup(
    source_lang: str = Query(..., description="Wikipedia source language code, e.g. de"),
    title: str = Query(..., description="Source Wikipedia title or term"),
    targets: str | None = Query(None, description="Comma-separated target languages, e.g. en,fr,es"),
    include_all_langlinks: bool = Query(True, description="Include the full interlanguage map."),
) -> ConceptLookupResult:
    try:
        target_langs = parse_target_langs(targets)
    except TargetLanguageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        return await lookup_concept_async(
            source_lang,
            title,
            target_langs,
            include_all_langlinks=include_all_langlinks,
        )
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Wikipedia API returned HTTP {exc.response.status_code}.",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not reach Wikipedia API: {exc}",
        ) from exc
