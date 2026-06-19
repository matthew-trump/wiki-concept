from __future__ import annotations

from .resolver import lookup_concept


def wiki_concept_lookup(source_lang: str, title: str, target_langs: list[str] | None = None) -> dict:
    """LangChain-friendly wrapper around the core lookup function."""
    return lookup_concept(source_lang, title, target_langs).model_dump()
