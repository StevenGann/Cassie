"""Append to PERSONALITY.md from AI-generated notes."""

from pathlib import Path


def append_personality_notes(persona_path: str | Path, note: str) -> None:
    """Append a line to PERSONALITY.md."""
    path = Path(persona_path) / "PERSONALITY.md"
    line = f"- {note.strip()}\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(line)
