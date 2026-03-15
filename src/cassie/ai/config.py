"""Resolve model_priority into provider instances."""

import logging
import os
from typing import Any

from cassie.config import get_settings
from cassie.ai.providers.base import AIProvider
from cassie.ai.providers.ollama import OllamaProvider
from cassie.ai.providers.claude import ClaudeProvider
from cassie.ai.providers.gemini import GeminiProvider

logger = logging.getLogger(__name__)


def _get_api_key(env_name: str | None) -> str | None:
    if not env_name:
        return None
    return os.environ.get(env_name, "").strip() or None


def build_providers() -> list[tuple[str, AIProvider]]:
    """Build (name, provider) list from model_priority and ai_providers config."""
    s = get_settings()
    priority = s.model_priority or []
    ai_providers = s.ai_providers or {}
    result: list[tuple[str, AIProvider]] = []

    for entry in priority:
        provider_key = entry.get("provider", "").lower()
        instance_idx = entry.get("instance", 0)
        model = entry.get("model", "")

        def _model_id(models: list, default: str) -> str:
            if not models:
                return default
            m = models[0]
            return m.get("id", m) if isinstance(m, dict) else str(m)

        if provider_key == "ollama":
            configs = ai_providers.get("ollama", [])
            if instance_idx < len(configs):
                cfg = configs[instance_idx]
                url = (s.ollama_base_url or cfg.get("url") or "http://localhost:11434")
                models = cfg.get("models", [])
                model_id = model or _model_id(models, s.ollama_model)
                result.append(("ollama", OllamaProvider(base_url=url, model=model_id)))
        elif provider_key == "anthropic":
            configs = ai_providers.get("anthropic", [])
            if instance_idx < len(configs):
                cfg = configs[instance_idx]
                env_key = cfg.get("api_key_env") or "ANTHROPIC_API_KEY"
                api_key = _get_api_key(env_key) or s.anthropic_api_key
                if api_key:
                    models = cfg.get("models", [])
                    model_id = model or _model_id(models, s.claude_model)
                    result.append(("anthropic", ClaudeProvider(api_key=api_key, model=model_id)))
        elif provider_key == "gemini":
            configs = ai_providers.get("gemini", [])
            if instance_idx < len(configs):
                cfg = configs[instance_idx]
                env_key = cfg.get("api_key_env") or "GEMINI_API_KEY"
                api_key = _get_api_key(env_key) or s.gemini_api_key
                if api_key:
                    models = cfg.get("models", [])
                    model_id = model or _model_id(models, s.gemini_model)
                    result.append(("gemini", GeminiProvider(api_key=api_key, model=model_id)))

    return result
