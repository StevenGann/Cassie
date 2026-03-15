"""Apply censorship to outgoing responses."""

import re
import logging
from pathlib import Path

from cassie.config import get_settings
from cassie.censorship.loader import load_censorship_rules
from cassie.censorship.model import CensorshipRules

logger = logging.getLogger(__name__)

GRACEFUL_DECLINE = "Hmm, I don't think I should talk about that! Let's talk about something else — what's your favourite animal?"

_ASS_EXCEPTIONS = {"class", "grass", "pass", "mass", "bass", "brass", "glass", "lass"}

def _get_rules(settings: object) -> CensorshipRules:
    persona_path = getattr(settings, "persona_path", "./data")
    return load_censorship_rules(persona_path)


def _check_never_say(text: str, rules: CensorshipRules) -> bool:
    """Return True if NEVER_SAY word found (with exceptions)."""
    lower = text.lower()
    for word in rules.never_say:
        if word == "ass":
            # Check ass with exceptions
            pattern = re.compile(r"\bass\b", re.IGNORECASE)
            for m in pattern.finditer(text):
                start, end = m.span()
                # Get surrounding context
                ctx_start = max(0, start - 10)
                ctx_end = min(len(text), end + 10)
                ctx = text[ctx_start:ctx_end].lower()
                if not any(ex in ctx for ex in _ASS_EXCEPTIONS):
                    return True
            continue
        if word == "hell":
            # Allow in geographic/historical - simple: if standalone
            if re.search(r"\bhell\b", lower):
                return True
            continue
        # Match whole word or as substring (e.g. "fuck" in "fucking")
        if word in lower or re.search(rf"\b{re.escape(word)}\b", lower):
            return True
    return False


def _apply_euphemisms(text: str, rules: CensorshipRules) -> str:
    """Replace euphemism words with alternatives."""
    result = text
    for word, replacement in rules.euphemisms.items():
        if "(decline" in replacement.lower():
            # Flag for decline - we'll handle in pass 2
            continue
        pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
        result = pattern.sub(replacement, result)
    return result


def apply_censorship(text: str, settings: object) -> str:
    """Apply censorship. Pass 1: rule-based. Pass 2: LLM if flagged (stub for now)."""
    if not getattr(settings, "censorship_enabled", True):
        return text

    rules = _get_rules(settings)

    # Pass 1: euphemism replacements
    result = _apply_euphemisms(text, rules)

    # Pass 1: NEVER_SAY check
    if _check_never_say(result, rules):
        logger.warning("[censorship] NEVER_SAY word detected, using graceful decline")
        return GRACEFUL_DECLINE

    return result
