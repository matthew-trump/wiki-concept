# WikiConcept

WikiConcept is a small Python project for concept-aligned lookup across Wikipedia languages.

Given a source language code and a Wikipedia page title or term, it resolves the Wikipedia concept and returns corresponding interlanguage page titles.

Example:

```bash
wiki-concept lookup de Rakete --targets en,fr,es,ru --json
```

This is not ordinary word translation. It is concept mapping through Wikipedia/Wikidata.

## First development goal

Build the core library and CLI before adding API/agent integrations.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,api,langchain,mcp]"
pytest
```

## Planned exposure layers

1. Core Python library
2. CLI
3. FastAPI endpoint
4. LangChain tool wrapper
5. MCP server
