"""Skill registry - discover and register available skills."""

from abc import ABC, abstractmethod
from typing import Protocol


class CassieSkill(Protocol):
    """Protocol for a Cassie skill."""

    name: str
    description: str

    async def run(self, query: str, *, channel: str = "text") -> str:
        """Execute the skill and return a string result. channel is 'text' or 'voice'."""
        ...


class SkillRegistry:
    """Registry of available skills."""

    def __init__(self) -> None:
        self._skills: list[CassieSkill] = []

    def register(self, skill: CassieSkill) -> None:
        self._skills.append(skill)

    def get_enabled_skills(self) -> list[CassieSkill]:
        return [s for s in self._skills if getattr(s, "enabled", True)]

    def build_instructions(self) -> str:
        """Build instructions for the AI about available skills."""
        skills = self.get_enabled_skills()
        if not skills:
            return ""
        lines = ["Available skills (use [SKILL:name: query] to invoke):"]
        for s in skills:
            lines.append(f"- {s.name}: {s.description}")
        return "\n".join(lines)

    def get_skill(self, name: str) -> CassieSkill | None:
        for s in self._skills:
            if s.name == name and getattr(s, "enabled", True):
                return s
        return None


_REGISTRY: SkillRegistry | None = None


def build_registry() -> SkillRegistry:
    """Build the skill registry and register built-in skills (Wikipedia, Google when configured)."""
    global _REGISTRY
    _REGISTRY = SkillRegistry()

    # Wikipedia - always available, no API key
    from cassie.skills.wikipedia import WikipediaSkill
    _REGISTRY.register(WikipediaSkill())

    # Web search (DuckDuckGo via ddgs) - no API key
    from cassie.skills.web_search import WebSearchSkill
    _REGISTRY.register(WebSearchSkill())

    # Texting style (acronyms, emoji) for text channel
    from cassie.skills.texting import TextingSkill
    _REGISTRY.register(TextingSkill())

    return _REGISTRY


def get_registry() -> SkillRegistry:
    """Return the global registry. Call build_registry first."""
    if _REGISTRY is None:
        build_registry()
    return _REGISTRY
