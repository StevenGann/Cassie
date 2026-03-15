"""Provider selection and fallback."""

import logging
import random

from cassie.ai.config import build_providers
from cassie.ai.failure_tracker import get_recently_failed_types
from cassie.ai.selector import is_simple_message, select_model_for_message
from cassie.ai.usage_tracker import get_idle_minutes, get_recent_activity
from cassie.config import get_settings

logger = logging.getLogger(__name__)

_PROVIDERS: list[tuple[str, object]] | None = None


def _get_providers() -> list[tuple[str, object]]:
    global _PROVIDERS
    if _PROVIDERS is None:
        _PROVIDERS = build_providers()
    return _PROVIDERS


def _apply_temporal_bias(
    providers: list[tuple[str, object]],
    window_minutes: int = 15,
) -> list[tuple[str, object]]:
    """Reorder providers using temporal bias and fuzziness.

    - High recent activity: prefer cheaper/faster (earlier in list)
    - Low recent activity: prefer high-quality (later in list)
    - Idle providers: boost chance of selection
    - Random noise: fuzzy, less predictable
    """
    n = len(providers)
    if n <= 1:
        return providers

    recent = get_recent_activity(window_minutes)
    activity_level = min(recent / 10.0, 1.0)  # 0..1, saturates at 10 calls

    scored: list[tuple[float, int, tuple[str, object]]] = []
    for i, item in enumerate(providers):
        tier = i / (n - 1) if n > 1 else 0  # 0=cheap, 1=premium

        # High activity -> favor cheap; low activity -> favor premium
        base = (1 - activity_level) * tier * 0.4 + activity_level * (1 - tier) * 0.4

        # Idle boost: provider not used lately gets higher score
        idle_min = get_idle_minutes(i)
        idle_boost = min(idle_min / 30.0, 1.0) * 0.25

        # Fuzzy randomness
        noise = random.uniform(-0.12, 0.12)

        score = base + idle_boost + noise
        scored.append((score, i, item))

    scored.sort(key=lambda x: -x[0])
    return [item for _, _, item in scored]


def _filter_recently_failed(providers: list[tuple[str, object]]) -> list[tuple[str, object]]:
    """Remove providers whose type recently failed (timeout, error)."""
    failed = get_recently_failed_types()
    if not failed:
        return providers
    return [(n, p) for n, p in providers if n.lower() not in failed]


async def get_providers_for_message(message: str) -> list[tuple[str, object]]:
    """Return ordered list of (name, provider). First is preferred. Applies temporal bias + fuzziness."""
    providers = _get_providers()
    if not providers:
        return []

    filtered = _filter_recently_failed(providers)
    if filtered:
        providers = filtered

    settings = get_settings()
    if not getattr(settings, "model_routing_enabled", True):
        return providers

    # Simple messages: use first (fast) model, but still apply temporal bias for variety
    if getattr(settings, "model_routing_skip_simple", True) and is_simple_message(message):
        return _apply_temporal_bias(providers)

    # Complex: optionally use routing LLM, then apply temporal bias
    routing_provider = providers[0][1] if providers else None
    selected = await select_model_for_message(message, providers, routing_provider)
    if selected:
        rest = [(n, p) for n, p in providers if n != selected]
        sel = [(n, p) for n, p in providers if n == selected]
        if sel:
            base_order = sel + rest
        else:
            base_order = providers
    else:
        base_order = providers

    return _apply_temporal_bias(base_order)


def get_provider_display_name(name: str, provider: object) -> str:
    """Return 'name/model' when provider has model, else name."""
    model = getattr(provider, "model", None)
    return f"{name}/{model}" if model else name


def get_provider_index_for_recording(name: str, provider: object) -> int:
    """Return the canonical index of (name, provider) for usage recording."""
    providers = _get_providers()
    for i, (n, p) in enumerate(providers):
        if n == name and p is provider:
            return i
    return -1
