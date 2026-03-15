"""Web search via DuckDuckGo (ddgs) - no API key required."""

import asyncio
import logging

logger = logging.getLogger(__name__)


def _search_sync(query: str, max_results: int = 5) -> list[dict]:
    """Run DDGS text search (blocking). Run via asyncio.to_thread from async code."""
    try:
        from ddgs import DDGS

        raw = DDGS().text(query, max_results=max_results)
        results: list[dict] = []
        for r in raw:
            results.append({
                "title": r.get("title", "Unknown"),
                "url": r.get("href", r.get("url", "")),
                "snippet": r.get("body", r.get("snippet", "")),
            })
        return results
    except Exception as e:
        logger.warning("[web_search] Search failed for %r: %s", query, e)
        return []


class WebSearchSkill:
    """Search the web via DuckDuckGo - no API key required."""

    name = "web_search"
    description = "Search the web for current information, news, or things not in Wikipedia."
    enabled = True

    async def run(self, query: str, *, channel: str = "text") -> str:
        """Search and return formatted results."""
        if not query or not query.strip():
            return ""

        query = query.strip()[:200]
        try:
            results = await asyncio.to_thread(_search_sync, query, max_results=5)
        except Exception as e:
            logger.exception("[web_search] Async search failed for %r: %s", query, e)
            return f"Web search failed: {e}"

        if not results:
            return f"No web results found for \"{query}\"."

        lines = []
        for r in results:
            title = r.get("title", "Unknown")
            snippet = r.get("snippet", "")
            url = r.get("url", "")
            lines.append(f"### {title}\n{snippet}")
            if url:
                lines.append(f"Source: {url}")
            lines.append("")
        return "## Web search results\n\n" + "\n".join(lines).strip()
