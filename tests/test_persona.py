"""Persona loading and update tests."""

from pathlib import Path

import pytest

from cassie.persona.loader import load_persona
from cassie.persona.updater import append_personality_notes


def test_load_persona():
    persona_path = Path(__file__).parent.parent / "data"
    p = load_persona(persona_path)
    assert "Cassie" in p
    assert "personality" in p.lower() or "friendly" in p.lower()


def test_load_persona_missing_returns_default(tmp_path):
    # Empty dir has no BASE-PERSONALITY.md or PERSONALITY.md
    p = load_persona(tmp_path)
    assert "Cassie" in p or "companion" in p.lower()


def test_append_personality_notes(tmp_path):
    append_personality_notes(tmp_path, "I like purple")
    f = tmp_path / "PERSONALITY.md"
    assert f.exists()
    assert "I like purple" in f.read_text()
