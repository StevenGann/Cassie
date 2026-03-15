"""GET /health - service health and provider status."""

from fastapi import APIRouter

from cassie.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    """Return service health and which AI providers are configured."""
    s = get_settings()
    primary = "ollama"  # default; updated by router when available
    if s.model_priority:
        primary = s.model_priority[0].get("provider", "ollama")

    return {
        "status": "ok",
        "primary_provider": primary,
        "ollama_configured": bool(s.ollama_base_url),
        "claude_configured": bool(s.anthropic_api_key),
        "gemini_configured": bool(s.gemini_api_key),
    }
