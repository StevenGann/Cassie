"""Pydantic models for censorship rules."""

from typing import Optional


class CensorshipRules:
    """Parsed censorship rules from CENSORSHIP.md."""

    def __init__(self) -> None:
        self.never_say: list[str] = []
        self.euphemisms: dict[str, str] = {}
        self.avoid_unless_asked: list[str] = []
