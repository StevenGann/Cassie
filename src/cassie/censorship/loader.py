"""Parse CENSORSHIP.md into rule sets."""

import re
from pathlib import Path

from cassie.censorship.model import CensorshipRules

# NEVER_SAY exceptions: "ass" allowed in these words
ASS_EXCEPTIONS = {"class", "grass", "pass", "mass", "bass", "brass", "glass", "lass"}


def _parse_never_say(content: str) -> list[str]:
    """Extract NEVER_SAY words from markdown list."""
    words = []
    in_section = False
    for line in content.splitlines():
        if "## NEVER_SAY" in line:
            in_section = True
            continue
        if in_section and line.strip().startswith("-"):
            m = re.match(r"-\s*(.+?)(?:\s*\(.*\))?$", line.strip())
            if m:
                word = m.group(1).strip().lower()
                if word and word not in words:
                    words.append(word)
        elif in_section and line.strip().startswith("#"):
            break
    return words


def _parse_euphemisms(content: str) -> dict[str, str]:
    """Extract EUPHEMISMS table: word -> replacement."""
    result = {}
    in_section = False
    for line in content.splitlines():
        if "## EUPHEMISMS" in line:
            in_section = True
            continue
        if in_section and "|" in line and not line.strip().startswith("|--"):
            parts = [p.strip() for p in line.split("|") if p.strip()]
            if len(parts) >= 2:
                words = parts[0].lower().split("/")
                replacement = parts[1]
                for w in words:
                    w = w.strip()
                    if w:
                        result[w] = replacement
        elif in_section and line.strip().startswith("#"):
            break
    return result


def load_censorship_rules(persona_path: str | Path) -> CensorshipRules:
    """Load and parse CENSORSHIP.md."""
    path = Path(persona_path) / "CENSORSHIP.md"
    rules = CensorshipRules()
    if not path.exists():
        return rules

    content = path.read_text(encoding="utf-8")
    rules.never_say = _parse_never_say(content)
    rules.euphemisms = _parse_euphemisms(content)
    return rules
