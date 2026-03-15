"""Observation marker extraction tests."""

import pytest

from cassie.ai.observations import extract_observations


def test_extract_cassie_note():
    text, cassie, user = extract_observations("Hello! [CASSIE_NOTE: I like purple.] Bye!")
    assert "Hello!" in text and "Bye!" in text
    assert "[CASSIE_NOTE:" not in text
    assert cassie == ["I like purple."]
    assert user == []


def test_extract_user_note():
    text, cassie, user = extract_observations("Sam loves rockets. [USER_NOTE: Sam loves space and rockets.]")
    assert "Sam loves rockets." in text
    assert "[USER_NOTE:" not in text
    assert user == ["Sam loves space and rockets."]
    assert cassie == []


def test_extract_both():
    text, cassie, user = extract_observations(
        "Hi [CASSIE_NOTE: I like dogs.] and [USER_NOTE: Jamie likes cats.] there."
    )
    assert "CASSIE_NOTE" not in text and "USER_NOTE" not in text
    assert cassie == ["I like dogs."]
    assert user == ["Jamie likes cats."]


def test_extract_none():
    text, cassie, user = extract_observations("Just plain text.")
    assert text == "Just plain text."
    assert cassie == []
    assert user == []
