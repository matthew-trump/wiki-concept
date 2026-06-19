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

## CLI usage

Run a lookup with table output:

```bash
wiki-concept lookup de Rakete --targets en,fr,es,ru
```

Run a lookup with JSON output:

```bash
wiki-concept lookup de Rakete --targets en,fr,es,ru --json
```

Omit the full interlanguage map when you only need requested target matches:

```bash
wiki-concept lookup de Rakete --targets en,fr,es,ru --no-all-langlinks --json
```

Run the FastAPI app:

```bash
uvicorn wiki_concept.api:app --reload
```

Then query it:

```bash
curl "http://127.0.0.1:8000/health"
curl "http://127.0.0.1:8000/lookup?source_lang=de&title=Rakete&targets=en,fr,es,ru&include_all_langlinks=false"
```

OpenAPI docs are available at:

```text
http://127.0.0.1:8000/docs
```

## Planned exposure layers

1. Core Python library
2. CLI
3. FastAPI endpoint
4. LangChain tool wrapper
5. MCP server
