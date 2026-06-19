from __future__ import annotations

from .resolver import lookup_concept


def wiki_concept_lookup(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
    include_all_langlinks: bool = True,
) -> dict:
    """LangChain-friendly wrapper around the core lookup function."""
    return lookup_concept(source_lang, title, target_langs, include_all_langlinks).model_dump()
