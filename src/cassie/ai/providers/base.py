"""Abstract AI provider interface and retry logic."""

import asyncio
from abc import ABC, abstractmethod


def _is_transient_error(exc: BaseException) -> bool:
    """True if the exception is retryable (timeout, rate limit, 503)."""
    if hasattr(exc, "status_code") and getattr(exc, "status_code") in (429, 503):
        return True
    name = type(exc).__name__
    if any(x in name for x in ("RateLimitError", "APITimeoutError", "APIConnectionError", "DeadlineExceeded", "ResourceExhausted")):
        return True
    try:
        import httpx
        if isinstance(exc, httpx.TimeoutException):
            return True
    except ImportError:
        pass
    msg = str(exc).lower()
    return "rate" in msg or "timeout" in msg or "503" in msg or "429" in msg


async def retry_async(coro_factory, retry_count: int = 3):
    """Execute coroutine with retries on transient errors. Exponential backoff: 1s, 2s, 4s."""
    last_exc = None
    for attempt in range(retry_count + 1):
        try:
            return await coro_factory()
        except BaseException as e:
            last_exc = e
            if attempt < retry_count and _is_transient_error(e):
                await asyncio.sleep(2**attempt)
                continue
            raise
    if last_exc:
        raise last_exc


class AIProvider(ABC):
    """Abstract base for AI providers (Ollama, Claude, Gemini)."""

    @abstractmethod
    async def generate(
        self,
        messages: list[dict],
        system: str | None = None,
        max_tokens: int = 1024,
    ) -> str:
        """Generate a response. messages: [{"role": "user"|"assistant", "content": str}]."""
        ...
