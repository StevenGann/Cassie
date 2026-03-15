"""Shared pytest fixtures."""

import pytest
from httpx import ASGITransport, AsyncClient

from cassie.main import app
from cassie.store import clear


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture(autouse=True)
def clear_store():
    clear()
    yield
    clear()


class MockProvider:
    """Mock AI provider for tests."""

    async def generate(self, messages, system=None, max_tokens=1024):
        return "Hello! I'm Cassie."
