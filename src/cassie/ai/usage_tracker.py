"""Track provider usage for temporal bias in model selection."""

import time
from collections import deque

# Rolling window: (timestamp, provider_index)
_usage: deque[tuple[float, int]] = deque(maxlen=500)


def record_use(provider_index: int) -> None:
    """Record that provider_index was used for a successful completion."""
    _usage.append((time.time(), provider_index))


def get_recent_activity(window_minutes: int = 15) -> int:
    """Return count of successful completions in the last window_minutes."""
    cutoff = time.time() - (window_minutes * 60)
    return sum(1 for ts, _ in _usage if ts >= cutoff)


def get_idle_minutes(provider_index: int) -> float:
    """Minutes since this provider was last used. Returns float('inf') if never."""
    for ts, idx in reversed(_usage):
        if idx == provider_index:
            return (time.time() - ts) / 60
    return float("inf")
