from __future__ import annotations

from typing import Any

import httpx


class MediaWikiClient:
    def __init__(self, timeout: float = 15.0, user_agent: str | None = None) -> None:
        self.timeout = timeout
        self.user_agent = user_agent or "wiki-concept/0.1 (educational project)"

    def api_url(self, lang: str) -> str:
        return f"https://{lang}.wikipedia.org/w/api.php"

    async def query_page(self, lang: str, title: str) -> dict[str, Any]:
        params = {
            "action": "query",
            "format": "json",
            "formatversion": "2",
            "redirects": "1",
            "prop": "langlinks|pageprops",
            "lllimit": "max",
            "titles": title,
        }
        headers = {"User-Agent": self.user_agent}
        async with httpx.AsyncClient(timeout=self.timeout, headers=headers) as client:
            response = await client.get(self.api_url(lang), params=params)
            response.raise_for_status()
            return response.json()
