"""Gemini (Google) genai provider."""

import asyncio
import logging

from google import genai
from google.genai import types

from cassie.ai.providers.base import AIProvider, retry_async
from cassie.config import get_settings

logger = logging.getLogger(__name__)


class GeminiProvider(AIProvider):
    """Google Gemini API provider."""

    def __init__(self, api_key: str, model: str) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    async def generate(
        self,
        messages: list[dict],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> str:
        """Call Gemini API."""
        contents = []
        for m in messages:
            if m.get("role") == "system":
                continue
            role = "user" if m.get("role") == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=m.get("content", ""))]))

        config = types.GenerateContentConfig(
            system_instruction=system or "",
            max_output_tokens=max_tokens,
        )

        def _sync_call() -> str:
            resp = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config,
            )
            return (resp.text or "") if resp else ""

        async def _call() -> str:
            return await asyncio.to_thread(_sync_call)

        return await retry_async(_call, get_settings().provider_retry_count)
