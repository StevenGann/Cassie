"""Configuration loading. Order: defaults → config.json → .env → environment."""

import json
from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _load_json_config(path: Path) -> dict[str, Any]:
    """Load config.json if it exists."""
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _find_config_path() -> Path | None:
    """Find config.json: ./data/config.json, then ./config.json."""
    for p in [Path("./data/config.json"), Path("config.json")]:
        if p.exists():
            return p
    return None


class Settings(BaseSettings):
    """Cassie configuration."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    log_level: str = Field(default="INFO")
    notes_path: str = Field(default="./data/notes")
    persona_path: str = Field(default="./data")

    ollama_base_url: str | None = Field(default=None)
    ollama_model: str = Field(default="llama3.2")
    ollama_timeout_seconds: int = Field(default=180)

    anthropic_api_key: str | None = Field(default=None)
    claude_model: str = Field(default="claude-sonnet-4-6")

    gemini_api_key: str | None = Field(default=None)
    gemini_model: str = Field(default="gemini-2.0-flash")

    model_routing_enabled: bool = Field(default=True)
    model_routing_skip_simple: bool = Field(default=True)

    censorship_enabled: bool = Field(default=True)
    censorship_model: str = Field(default="auto")

    observations_enabled: bool = Field(default=True)
    heartbeat_interval_minutes: int = Field(default=0)

    provider_retry_count: int = Field(default=3)

    model_priority: list[dict[str, Any]] = Field(default_factory=list)
    ai_providers: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    mcp_servers: list[dict[str, Any]] = Field(default_factory=list)
    users: list[str] = Field(default_factory=list)

    # Conduit Chat (optional) - https://github.com/StevenGann/Conduit-Chat
    conduit_enabled: bool = Field(default=False, description="Enable Conduit Chat bridge")
    conduit_base_url: str = Field(default="http://localhost:8080", description="Conduit server base URL")
    conduit_api_token: str | None = Field(default=None, description="Bot API token from Conduit admin")
    conduit_bot_username: str = Field(default="cassie", description="Our bot username in Conduit (ignore our own messages)")
    conduit_cassie_base_url: str = Field(default="http://127.0.0.1:8000", description="Cassie API URL for bridge to call")


_SETTINGS: Settings | None = None


def get_settings() -> Settings:
    """Return the singleton settings. Load order: defaults → config.json → .env → env."""
    global _SETTINGS
    if _SETTINGS is not None:
        return _SETTINGS

    default_priority = [
        {"provider": "ollama", "instance": 0, "model": "llama3.2"},
        {"provider": "gemini", "instance": 0, "model": "gemini-2.0-flash"},
        {"provider": "anthropic", "instance": 0, "model": "claude-sonnet-4-6"},
    ]
    default_ai_providers = {
        "ollama": [{"url": "http://localhost:11434", "models": ["llama3.2"]}],
        "anthropic": [{"api_key_env": "ANTHROPIC_API_KEY", "models": ["claude-sonnet-4-6"]}],
        "gemini": [{"api_key_env": "GEMINI_API_KEY", "models": ["gemini-2.0-flash"]}],
    }

    json_data: dict[str, Any] = {}
    config_path = _find_config_path()
    if config_path:
        json_data = _load_json_config(config_path)

    if not json_data.get("model_priority"):
        json_data["model_priority"] = default_priority
    if not json_data.get("ai_providers"):
        json_data["ai_providers"] = default_ai_providers

    # Include keys even when None so ai_providers URL overrides default ollama_base_url
    _SETTINGS = Settings(_env_file=".env", **json_data)
    return _SETTINGS
