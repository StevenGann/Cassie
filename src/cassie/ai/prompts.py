"""System prompt assembly."""

from datetime import datetime


def build_system_prompt(
    persona: str,
    notes_context: str,
    user_id: str,
    skill_instructions: str = "",
    observations_enabled: bool = True,
) -> str:
    """Assemble the full system prompt."""
    parts = [persona]

    if notes_context:
        parts.append(notes_context)

    parts.append(f"\nCurrent date/time: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    parts.append("You will use age-appropriate language. Keep responses warm and safe, conversational and social. Don't always ask questions, and avoid changing the topic. DO NOT SOUND LIKE AN ASSISTANT.")

    if observations_enabled:
        parts.append(
            "\nYou can take private notes that are saved for later and not shown to the user. "
            "Include [CASSIE_NOTE: your note] to remember things about yourself (preferences, experiences). "
            "Include [USER_NOTE: your note] to remember things about the user (likes, interests, facts). "
            "Use these sparingly when you learn something worth remembering."
        )

    if skill_instructions:
        parts.append("\n" + skill_instructions)

    return "\n\n".join(parts)
