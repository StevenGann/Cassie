"""In-memory log ring buffer for debug UI."""

import logging
from collections import deque
from dataclasses import dataclass, field
from typing import Iterator


@dataclass
class LogEntry:
    """Single log entry."""

    level: str
    message: str
    name: str = ""


_RING: deque[LogEntry] = deque(maxlen=1000)


def _handler(record: logging.LogRecord) -> None:
    _RING.append(LogEntry(
        level=record.levelname,
        message=record.getMessage(),
        name=record.name,
    ))


def install_log_handler() -> None:
    """Install a handler that pushes logs to the ring buffer."""
    h = logging.Handler()
    h.emit = lambda r: _handler(r)
    logging.root.addHandler(h)


def get_logs(
    level: str | None = None,
    search: str | None = None,
    limit: int = 100,
) -> list[dict]:
    """Return recent log entries, optionally filtered."""
    entries: list[LogEntry] = list(_RING)
    if level:
        level_upper = level.upper()
        entries = [e for e in entries if e.level == level_upper]
    if search:
        search_lower = search.lower()
        entries = [e for e in entries if search_lower in e.message.lower()]
    result = entries[-limit:]
    return [
        {"level": e.level, "message": e.message, "name": e.name}
        for e in result
    ]
