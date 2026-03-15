"""Execute [SKILL:name: query] markers from AI response."""

import re
import logging
from typing import Any

SKILL_PATTERN = re.compile(r"\[SKILL:\s*([a-zA-Z0-9_]+)\s*:\s*([^\]]*)\]", re.IGNORECASE)

logger = logging.getLogger(__name__)


async def execute_skills(
    response_text: str,
    provider: Any,
    history: list[dict],
    user_message: str,
    system_prompt: str,
    *,
    channel: str = "text",
) -> str:
    """Extract [SKILL:name: query] markers, run skills, do follow-up AI call to incorporate results."""
    from cassie.skills.registry import get_registry

    registry = get_registry()
    matches = list(SKILL_PATTERN.finditer(response_text))
    if not matches or not provider:
        return response_text

    context_parts = []
    for m in matches:
        name = m.group(1).strip()
        query = m.group(2).strip()
        skill = registry.get_skill(name)
        if skill:
            try:
                result = await skill.run(query, channel=channel)
                if result:
                    context_parts.append(result)
            except Exception as e:
                logger.warning("[skills] Skill %s failed: %s", name, e)

    if not context_parts:
        # Strip markers and return
        return SKILL_PATTERN.sub("", response_text).strip()

    combined = "\n\n".join(context_parts)
    follow_up_system = f"{system_prompt}\n\nUse this information:\n{combined}\n\nIncorporate naturally. Do not output [SKILL:...] markers."

    try:
        msgs = history + [{"role": "user", "content": user_message}]
        result = await provider.generate(messages=msgs, system=follow_up_system)
        return (result or "").strip()
    except Exception as e:
        logger.warning("[skills] Follow-up AI call failed: %s", e)
        return SKILL_PATTERN.sub("", response_text).strip()
