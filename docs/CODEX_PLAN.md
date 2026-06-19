# Codex Implementation Plan

## Mission

Implement WikiConcept as a small, reliable Python project.

## Phase 1 - Complete

- Confirmed project installs with `pip install -e ".[dev,api,langchain,mcp]"`.
- Ran tests.
- Added HTTP tests using `pytest-httpx`.
- Validated lookup behavior for:
  - de:Rakete
  - fr:Fusée
  - en:Rocket

## Phase 2 - Complete

Improved resolver:

- handles redirects explicitly
- handles missing pages
- detects disambiguation pages
- supports returning all langlinks or only target languages
- preserves warnings

## Phase 3 - Complete

CLI polish:

- plain table output
- JSON output
- helpful error messages
- examples in README

## Phase 4 - Complete

FastAPI:

- `/health`
- `/lookup`
- OpenAPI docs
- basic error handling

## Phase 5

Agent exposure:

- LangChain tool wrapper
- MCP server implementation

## Stop condition

The project is usable when:

```bash
wiki-concept lookup de Rakete --targets en,fr,es,ru --json
```

returns structured concept-aligned results.
