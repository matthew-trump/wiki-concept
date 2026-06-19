from __future__ import annotations

from fastapi import FastAPI, Query

from .models import ConceptLookupResult
from .resolver import lookup_concept_async

app = FastAPI(title="WikiConcept API", version="0.1.0")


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
    target_langs = [x.strip() for x in targets.split(",")] if targets else None
    return await lookup_concept_async(
        source_lang,
        title,
        target_langs,
        include_all_langlinks=include_all_langlinks,
    )
