"""Load/save notes files."""

from pathlib import Path


class NotesService:
    """Service for reading and appending to notes files."""

    def __init__(self, notes_path: str | Path) -> None:
        self.notes_path = Path(notes_path)

    def load_user(self, user_id: str) -> str:
        """Load notes for a user."""
        p = self.notes_path / f"{user_id}.md"
        if p.exists():
            return p.read_text(encoding="utf-8").strip()
        return ""

    def load_cassie(self) -> str:
        """Load Cassie's own notes."""
        p = self.notes_path / "cassie.md"
        if p.exists():
            return p.read_text(encoding="utf-8").strip()
        return ""

    def append_user(self, user_id: str, line: str) -> None:
        """Append a line to user notes."""
        self.notes_path.mkdir(parents=True, exist_ok=True)
        p = self.notes_path / f"{user_id}.md"
        with open(p, "a", encoding="utf-8") as f:
            f.write(line.strip() + "\n")
