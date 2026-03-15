"""Censorship filter unit tests."""

import tempfile
from pathlib import Path

import pytest

from cassie.censorship.loader import load_censorship_rules, _parse_never_say, _parse_euphemisms
from cassie.censorship.filter import apply_censorship, GRACEFUL_DECLINE


def test_parse_never_say():
    content = """
## NEVER_SAY
These words must never appear.

- fuck
- shit
- ass (unless in class, grass)
"""
    words = _parse_never_say(content)
    assert "fuck" in words
    assert "shit" in words
    assert "ass" in words


def test_parse_euphemisms():
    content = """
## EUPHEMISMS
| Word / Phrase | Replacement |
| kill / killed | hurt / get hurt |
| die | pass away |
"""
    d = _parse_euphemisms(content)
    assert "kill" in d or "killed" in d
    assert d.get("kill") == "hurt / get hurt" or d.get("killed") == "hurt / get hurt"


def test_apply_censorship_never_say():
    class S:
        censorship_enabled = True
        persona_path = Path(__file__).parent.parent / "data"
    result = apply_censorship("That is fucking great!", S())
    assert result == GRACEFUL_DECLINE


def test_apply_censorship_euphemism():
    class S:
        censorship_enabled = True
        persona_path = Path(__file__).parent.parent / "data"
    result = apply_censorship("The character was killed in the story.", S())
    assert "hurt" in result or "killed" not in result.lower() or result == GRACEFUL_DECLINE


def test_apply_censorship_safe():
    class S:
        censorship_enabled = True
        persona_path = Path(__file__).parent.parent / "data"
    result = apply_censorship("Hello! I love cats and dogs.", S())
    assert result == "Hello! I love cats and dogs."
    assert result != GRACEFUL_DECLINE


def test_apply_censorship_disabled():
    class S:
        censorship_enabled = False
        persona_path = Path(".")
    result = apply_censorship("Anything goes here.", S())
    assert result == "Anything goes here."
