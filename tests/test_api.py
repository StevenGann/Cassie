"""API endpoint tests."""

import pytest
from httpx import AsyncClient

from cassie.main import app
from cassie.store import clear
from cassie.ai.config import build_providers


@pytest.fixture
async def client():
    from httpx import ASGITransport
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.fixture(autouse=True)
def reset():
    clear()
    yield


@pytest.mark.asyncio
async def test_root(client: AsyncClient):
    r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Cassie"
    assert "version" in data


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    r = await client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "primary_provider" in data


@pytest.mark.asyncio
async def test_users(client: AsyncClient):
    r = await client.get("/users")
    assert r.status_code == 200
    data = r.json()
    assert "users" in data
    assert isinstance(data["users"], list)


@pytest.mark.asyncio
async def test_chat_invalid_user_id(client: AsyncClient):
    r = await client.post("/users/a/b/chat", json={"message": "hi"})
    assert r.status_code == 404  # path not matching


@pytest.mark.asyncio
async def test_chat_invalid_body(client: AsyncClient):
    r = await client.post("/users/sam/chat", json={})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_chat_empty_message(client: AsyncClient):
    r = await client.post("/users/sam/chat", json={"message": ""})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_debug_logs(client: AsyncClient):
    r = await client.get("/debug/logs")
    assert r.status_code == 200
    data = r.json()
    assert "logs" in data


@pytest.mark.asyncio
async def test_debug_config(client: AsyncClient):
    r = await client.get("/debug/config")
    assert r.status_code == 200
    data = r.json()
    assert "log_level" in data or "ollama_base_url" in data
