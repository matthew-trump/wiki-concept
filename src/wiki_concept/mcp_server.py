from __future__ import annotations

# Placeholder for a future MCP server.
#
# Intended MCP tool:
#   wiki_concept_lookup(
#       source_lang: str,
#       title: str,
#       target_langs: list[str] | None,
#       include_all_langlinks: bool,
#   )

from .resolver import lookup_concept


def wiki_concept_lookup_tool(
    source_lang: str,
    title: str,
    target_langs: list[str] | None = None,
    include_all_langlinks: bool = True,
) -> dict:
    return lookup_concept(source_lang, title, target_langs, include_all_langlinks).model_dump()
