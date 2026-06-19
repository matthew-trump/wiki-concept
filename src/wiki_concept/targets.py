from __future__ import annotations

import re

LANG_CODE_RE = re.compile(r"^[a-z][a-z0-9-]*$")


class TargetLanguageError(ValueError):
    pass


def parse_target_langs(targets: str | None) -> list[str] | None:
    if targets is None:
        return None

    langs = []
    for raw_lang in targets.split(","):
        lang = raw_lang.strip().lower()
        if not lang:
            continue
        if not LANG_CODE_RE.match(lang):
            raise TargetLanguageError(
                f"Invalid language code '{raw_lang.strip()}'. "
                "Use Wikipedia language codes like en, fr, or be-tarask."
            )
        if lang not in langs:
            langs.append(lang)

    if not langs:
        raise TargetLanguageError("Provide at least one target language.")

    return langs
