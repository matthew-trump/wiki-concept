# Agentic Use

WikiConcept is useful as a tool for AI agents that need multilingual concept alignment.

## Example uses

- Build multilingual glossaries.
- Compare technical vocabulary across languages.
- Research historical terms in German, French, Russian, Italian, and English.
- Assist language-learning tools.
- Check whether two titles refer to the same Wikidata concept.

## Tool contract

```json
{
  "tool": "wiki_concept_lookup",
  "args": {
    "source_lang": "de",
    "title": "Rakete",
    "target_langs": ["en", "fr", "es", "ru"]
  }
}
```

## Agent instruction example

Use WikiConcept when you need concept-aligned equivalents across Wikipedia languages.
Do not use it as a general dictionary.
Prefer it for named concepts, historical topics, technical terms, places, people, organizations, and scientific concepts.
