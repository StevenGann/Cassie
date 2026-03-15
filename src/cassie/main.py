"""Cassie - Child-safe AI companion. FastAPI application entry point."""

import asyncio
import logging
import sys

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from cassie.api.routes import chat, debug, health, users
from cassie.config import get_settings
from cassie.log_buffer import install_log_handler

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: build skill registry, connect MCP, optional Conduit bridge. Shutdown: stop all."""
    from cassie.skills.registry import build_registry
    registry = build_registry()
    logging.info("[startup] Skill registry initialized")

    mcp_manager = None
    mcp_configs = getattr(settings, "mcp_servers", []) or []
    if mcp_configs:
        try:
            from cassie.mcp.client import MCPClientManager
            mcp_manager = MCPClientManager(mcp_configs, registry)
            await mcp_manager.connect_all()
            logging.info("[startup] MCP client manager connected")
        except Exception as e:
            logging.warning("[startup] MCP connection failed: %s", e)

    conduit_stop = asyncio.Event()
    conduit_task = None
    if getattr(settings, "conduit_enabled", False):
        try:
            from cassie.conduit.bridge import start_conduit_bridge
            conduit_task = start_conduit_bridge(
                conduit_base_url=settings.conduit_base_url,
                conduit_api_token=settings.conduit_api_token or "",
                conduit_bot_username=settings.conduit_bot_username,
                conduit_cassie_base_url=settings.conduit_cassie_base_url,
                stop=conduit_stop,
            )
            if conduit_task:
                logging.info("[startup] Conduit Chat bridge started")
        except Exception as e:
            logging.warning("[startup] Conduit bridge failed: %s", e)

    yield

    if conduit_task is not None:
        conduit_stop.set()
        try:
            await asyncio.wait_for(conduit_task, timeout=5.0)
        except asyncio.TimeoutError:
            conduit_task.cancel()
        except Exception as e:
            logging.warning("[shutdown] Conduit bridge stop: %s", e)
    if mcp_manager:
        try:
            await mcp_manager.close_all()
        except Exception as e:
            logging.warning("[shutdown] MCP close failed: %s", e)


logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
install_log_handler()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Cassie",
    description="Child-safe AI companion - HTTP API for conversation",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(users.router)
app.include_router(chat.router)
app.include_router(debug.router)


@app.get("/")
async def root() -> dict[str, str]:
    """Service identity."""
    return {"name": "Cassie", "version": "0.1.0", "docs": "/docs"}
