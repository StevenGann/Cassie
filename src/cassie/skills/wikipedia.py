"""Wikipedia search skill - look up facts and summaries."""

import html
import logging

import httpx

logger = logging.getLogger(__name__)

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"


class WikipediaSkill:
    """Search Wikipedia and return a short, age-appropriate summary."""

    name = "wikipedia"
    description = "Look up facts and information on Wikipedia. Use for questions about people, animals, places, science, history."
    enabled = True

    async def run(self, query: str, *, channel: str = "text") -> str:
        """Search Wikipedia and return top result summary."""
        if not query or not query.strip():
            return ""

        query = query.strip()[:200]  # Limit length
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Search
            r = await client.get(
                WIKIPEDIA_API,
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": query,
                    "format": "json",
                    "origin": "*",
                    "utf8": 1,
                },
            )
            r.raise_for_status()
            data = r.json()
            search = data.get("query", {}).get("search", [])
            if not search:
                return f"Wikipedia doesn't have an article about \"{query}\" that I could find."

            first = search[0]
            page_id = first.get("pageid")
            title = first.get("title", "")
            snippet = first.get("snippet", "")

            # Decode HTML entities
            title = html.unescape(title)
            snippet = html.unescape(snippet.replace("<span class=\"searchmatch\">", "").replace("</span>", ""))

            # Optionally get a longer intro (first 2-3 sentences)
            try:
                ex = await client.get(
                    WIKIPEDIA_API,
                    params={
                        "action": "query",
                        "prop": "extracts",
                        "exintro": 1,
                        "explaintext": 1,
                        "exsentences": 3,
                        "pageids": page_id,
                        "format": "json",
                        "origin": "*",
                    },
                )
                ex.raise_for_status()
                pages = ex.json().get("query", {}).get("pages", {})
                extract = pages.get(str(page_id), {}).get("extract", "")
                if extract:
                    return f"Wikipedia ({title}): {extract}"
            except Exception as e:
                logger.debug("[wikipedia] Extract failed, using snippet: %s", e)

            return f"Wikipedia ({title}): {snippet}..."
