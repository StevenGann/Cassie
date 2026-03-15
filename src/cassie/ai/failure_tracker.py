"""Track provider failures for robust fallback."""

import time
from collections import deque

# (timestamp, provider_type) e.g. (ts, "ollama")
_failures: deque[tuple[float, str]] = deque(maxlen=200)
_WINDOW_MINUTES = 5


def record_failure(provider_type: str) -> None:
    """Record that this provider type failed (timeout, error, etc.)."""
    _failures.append((time.time(), provider_type.lower()))


def get_recently_failed_types(window_minutes: int = _WINDOW_MINUTES) -> set[str]:
    """Return provider types that failed in the last window_minutes."""
    cutoff = time.time() - (window_minutes * 60)
    return {t for ts, t in _failures if ts >= cutoff}


def should_skip_provider(provider_type: str, window_minutes: int = _WINDOW_MINUTES) -> bool:
    """True if this provider type recently failed and should be skipped."""
    return provider_type.lower() in get_recently_failed_types(window_minutes)
