"""Claude (Anthropic) SDK provider."""

import logging

from anthropic import AsyncAnthropic

from cassie.ai.providers.base import AIProvider, retry_async
from cassie.config import get_settings

logger = logging.getLogger(__name__)


class ClaudeProvider(AIProvider):
    """Anthropic Claude API provider."""

    def __init__(self, api_key: str, model: str) -> None:
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def generate(
        self,
        messages: list[dict],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> str:
        """Call Claude API."""
        # Anthropic expects alternating user/assistant; system is separate
        api_messages = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"]

        async def _call() -> str:
            resp = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system or "",
                messages=api_messages,
            )
            return (resp.content[0].text if resp.content else "") or ""

        return await retry_async(_call, get_settings().provider_retry_count)
