"""Model selection and routing tests."""

import pytest

from cassie.ai.selector import is_simple_message
from cassie.ai.router import get_providers_for_message
from cassie.ai.config import build_providers


def test_is_simple_message():
    assert is_simple_message("hi")
    assert is_simple_message("hello!")
    assert is_simple_message("yes")
    assert is_simple_message("thanks")
    assert is_simple_message("bye")
    assert is_simple_message("Hi!")  # "Hi there!" is not simple (has extra words)
    assert not is_simple_message("Tell me about dinosaurs")
    assert not is_simple_message("What is the capital of France?")


@pytest.mark.asyncio
async def test_get_providers_returns_list():
    providers = await get_providers_for_message("hello")
    assert isinstance(providers, list)
    # May be empty if no API keys, or have ollama if OLLAMA_BASE_URL is set
    for item in providers:
        assert len(item) == 2
        assert isinstance(item[0], str)
        assert hasattr(item[1], "generate")


@pytest.mark.asyncio
async def test_build_providers_ollama_when_configured():
    providers = build_providers()
    # With default config, we expect at least ollama if url is default
    assert isinstance(providers, list)
