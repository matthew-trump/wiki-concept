from __future__ import annotations

# Placeholder for a future MCP server.
#
# Intended MCP tool:
#   wiki_concept_lookup(source_lang: str, title: str, target_langs: list[str] | None)

from .resolver import lookup_concept


def wiki_concept_lookup_tool(source_lang: str, title: str, target_langs: list[str] | None = None) -> dict:
    return lookup_concept(source_lang, title, target_langs).model_dump()
