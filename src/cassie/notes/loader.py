"""Load notes and inject into prompt context."""

from pathlib import Path


def load_notes_for_chat(user_id: str, notes_path: str | Path, persona_path: str | Path) -> str:
    """Load cassie.md and {user_id}.md and format for system prompt."""
    notes_dir = Path(notes_path)
    parts = []

    cassie_notes = notes_dir / "cassie.md"
    if cassie_notes.exists():
        content = cassie_notes.read_text(encoding="utf-8").strip()
        if content:
            parts.append(f"## Cassie's notes\n{content}")

    user_notes = notes_dir / f"{user_id}.md"
    if user_notes.exists():
        content = user_notes.read_text(encoding="utf-8").strip()
        if content:
            parts.append(f"## Notes about {user_id}\n{content}")

    if not parts:
        return ""
    return "\n\n".join(parts)
