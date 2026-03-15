"""Model selection: simple heuristic or routing LLM."""

import re
import logging
from typing import Any

SIMPLE_PATTERN = re.compile(
    r"^(hi|hello|hey|yes|no|ok|okay|thanks|thank\s+you|bye|goodbye|good\s+morning|good\s+night)[\.!?\s]*$",
    re.IGNORECASE,
)


def is_simple_message(message: str) -> bool:
    """True if message matches simple greeting/acknowledgment patterns."""
    return bool(SIMPLE_PATTERN.match(message.strip()))


async def select_model_for_message(
    message: str,
    providers: list[tuple[str, Any]],
    routing_provider: Any,
) -> str | None:
    """Ask routing LLM which model to use. Returns model key or None to use first."""
    if not providers or not routing_provider:
        return None

    model_descriptions = []
    for idx, (name, _) in enumerate(providers):
        model_descriptions.append(f"{idx}: {name} (fast/cheap for simple; capable for complex)")

    prompt = f"""You are a routing model. Given the user message, choose the best model index (0-{len(providers)-1}).
Models: {', '.join(m.split('(')[0].strip() for m in model_descriptions)}
Rule: Use 0 (fast) for greetings, simple yes/no, thanks. Use higher index for complex questions or storytelling.

User message: "{message}"

Reply with ONLY a single digit 0-{len(providers)-1}, nothing else."""

    try:
        resp = await routing_provider.generate(
            messages=[{"role": "user", "content": prompt}],
            system="You reply with exactly one digit.",
            max_tokens=10,
        )
        digit = (resp or "").strip()
        for c in digit:
            if c.isdigit():
                idx = int(c)
                if 0 <= idx < len(providers):
                    return providers[idx][0]
                break
    except Exception as e:
        logging.getLogger(__name__).warning("[selector] Routing LLM failed: %s", e)
    return None
