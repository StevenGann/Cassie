"""Load and merge BASE-PERSONALITY + PERSONALITY."""

from pathlib import Path


def load_persona(persona_path: str | Path) -> str:
    """Load and merge BASE-PERSONALITY.md and PERSONALITY.md."""
    base = Path(persona_path)
    parts = []

    base_file = base / "BASE-PERSONALITY.md"
    if base_file.exists():
        parts.append(base_file.read_text(encoding="utf-8").strip())

    personality_file = base / "PERSONALITY.md"
    if personality_file.exists():
        content = personality_file.read_text(encoding="utf-8").strip()
        if content:
            parts.append(f"\n\n{content}")

    return "\n\n".join(parts) if parts else "You are Cassie, a friendly AI companion for children."
