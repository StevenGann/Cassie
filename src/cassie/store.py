"""Per-user in-memory conversation history."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

# Per-user conversation history: list of {role, content, timestamp}
_history: dict[str, list[dict[str, Any]]] = defaultdict(list)
_conv_ids: dict[str, str] = {}
_conv_counter = 0


def get_history(user_id: str) -> list[dict[str, Any]]:
    """Return conversation history for a user as messages for the AI API."""
    msgs = _history.get(user_id, [])
    return [{"role": m["role"], "content": m["content"]} for m in msgs]


def append(user_id: str, role: str, content: str, *, timestamp: datetime | None = None) -> None:
    """Append a message to the user's history."""
    _history[user_id].append({
        "role": role,
        "content": content,
        "timestamp": timestamp or datetime.now(),
    })


def get_conversation_id(user_id: str) -> str:
    """Return a conversation ID for the user (generated on first access)."""
    global _conv_counter
    if user_id not in _conv_ids:
        _conv_counter += 1
        _conv_ids[user_id] = f"conv_{_conv_counter}"
    return _conv_ids[user_id]


def clear(user_id: str | None = None) -> None:
    """Clear history for a user or all users. Used in tests."""
    global _history, _conv_ids
    if user_id is None:
        _history = defaultdict(list)
        _conv_ids = {}
    else:
        _history.pop(user_id, None)
        _conv_ids.pop(user_id, None)
