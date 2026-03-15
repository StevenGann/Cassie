"""MCP client connection management."""

import logging

logger = logging.getLogger(__name__)


class MCPClientManager:
    """Manages connections to MCP servers."""

    def __init__(self, server_configs: list[dict], registry: object) -> None:
        self._configs = server_configs
        self._registry = registry
        self._clients: list[object] = []

    async def connect_all(self) -> None:
        """Connect to all configured MCP servers."""
        for cfg in self._configs:
            try:
                # TODO: implement MCP connection via mcp package
                logger.info("[mcp] Would connect to %s", cfg.get("name", "unknown"))
            except Exception as e:
                logger.warning("[mcp] Failed to connect %s: %s", cfg.get("name"), e)

    async def close_all(self) -> None:
        """Close all MCP connections."""
        self._clients.clear()
