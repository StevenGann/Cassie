"""Ollama HTTP provider."""

import logging

import httpx

from cassie.ai.providers.base import AIProvider, retry_async
from cassie.config import get_settings

logger = logging.getLogger(__name__)


class OllamaProvider(AIProvider):
    """Ollama HTTP API provider."""

    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate(
        self,
        messages: list[dict],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> str:
        """Call Ollama /api/chat."""
        msgs = list(messages)
        if system:
            msgs = [{"role": "system", "content": system}] + msgs

        payload = {
            "model": self.model,
            "messages": msgs,
            "stream": False,
            "options": {"num_predict": max_tokens},
        }

        timeout = getattr(get_settings(), "ollama_timeout_seconds", 180)
        async def _call() -> str:
            async with httpx.AsyncClient(timeout=float(timeout)) as client:
                r = await client.post(f"{self.base_url}/api/chat", json=payload)
                r.raise_for_status()
                data = r.json()
                return data.get("message", {}).get("content", "")

        return await retry_async(_call, get_settings().provider_retry_count)
