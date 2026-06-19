from __future__ import annotations

from pydantic import BaseModel, Field


class SourcePage(BaseModel):
    lang: str
    input_title: str
    resolved_title: str | None = None
    page_id: int | None = None
    redirected_from: str | None = None
    is_disambiguation: bool = False


class ConceptLookupResult(BaseModel):
    source: SourcePage
    wikidata_id: str | None = None
    matches: dict[str, str] = Field(default_factory=dict)
    all_langlinks: dict[str, str] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
