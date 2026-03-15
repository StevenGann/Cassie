"""Strip system prompt bleed from AI responses."""

# Line prefixes that indicate prompt bleed (model echoing system instructions)
_PROMPT_BLEED_PREFIXES = (
    "Current date/time:",
    "You will use age-appropriate",
    "You will continue to use age-appropriate",
    "Keep responses warm and safe",
    "Avoid using technical jargon",
    "Don't always ask questions",
    "DO NOT SOUND LIKE AN ASSISTANT",
)


def strip_prompt_bleed(text: str) -> str:
    """Remove lines that look like echoed system prompt fragments."""
    if not text or not text.strip():
        return text
    lines = text.split("\n")
    kept: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            kept.append(line)
            continue
        if any(stripped.startswith(p) for p in _PROMPT_BLEED_PREFIXES):
            continue
        kept.append(line)
    result = "\n".join(kept).strip()
    return result if result else text
