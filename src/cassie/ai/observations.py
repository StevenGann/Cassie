"""Extract [CASSIE_NOTE:] and [USER_NOTE:] markers from AI responses."""

import re

CASSIE_NOTE_PATTERN = re.compile(r"\[CASSIE_NOTE:\s*([^\]]*)\]", re.IGNORECASE)
USER_NOTE_PATTERN = re.compile(r"\[USER_NOTE:\s*([^\]]*)\]", re.IGNORECASE)


def extract_observations(text: str) -> tuple[str, list[str], list[str]]:
    """Extract observation markers. Returns (cleaned_text, cassie_notes, user_notes)."""
    cassie_notes: list[str] = []
    user_notes: list[str] = []

    def repl_cassie(m: re.Match) -> str:
        content = m.group(1).strip()
        if content:
            cassie_notes.append(content)
        return ""

    def repl_user(m: re.Match) -> str:
        content = m.group(1).strip()
        if content:
            user_notes.append(content)
        return ""

    cleaned = CASSIE_NOTE_PATTERN.sub(repl_cassie, text)
    cleaned = USER_NOTE_PATTERN.sub(repl_user, cleaned)
    return cleaned.strip(), cassie_notes, user_notes
