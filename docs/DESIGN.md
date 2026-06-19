# Design Notes

## Problem

Ordinary translation maps words. WikiConcept maps concepts.

For example, German `Rakete` maps to the Wikipedia concept that also has an English page `Rocket`, French `Fusée`, Spanish `Cohete`, and so on.

## Architecture

```text
CLI / FastAPI / LangChain / MCP
        |
        v
Core resolver
        |
        v
MediaWiki API / Wikidata
```

## Why not start with LangChain?

The core problem is not an LLM problem. It is an API integration and data-normalization problem.

Build a reliable deterministic tool first. Then expose it to agents.

## Ambiguity

Ambiguous terms are the main challenge:

- Bank
- Mercury
- Jaguar
- Apollo
- Washington

The first version assumes the source term resolves to a single Wikipedia page. Later versions should support candidate search and disambiguation pages.
