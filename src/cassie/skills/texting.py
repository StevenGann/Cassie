"""Texting-style skill: respond like a preteen girl typing on a cellphone."""

# Style guide for the follow-up AI pass. Used when model invokes [SKILL:texting: ...].
TEXTING_STYLE = """Rewrite your reply in casual texting style, like a preteen girl on her phone:
- Use common acronyms: lol, omg, idk, tbh, ngl, brb, ttyl, ikr, ofc, wtv, imo, fr, lowkey
- Add a few emoji naturally (e.g. 😊 😂 👍 ❤️ ✨ 🙂 💕 🤷 🙃) but don't overdo it
- Mostly lowercase; short sentences; can drop periods
- Sound like texting a friend, not writing an essay"""


class TextingSkill:
    """Apply preteen texting style: acronyms, emoji, casual shorthand."""

    name = "texting"
    description = "Reply in texting style (acronyms, emoji, casual like a preteen on a cellphone). Use when the user is chatting by text and you want to match that vibe."
    enabled = True

    async def run(self, query: str, *, channel: str = "text") -> str:
        """Return style instructions for the follow-up pass. Only for text channel."""
        if channel != "text":
            return ""
        return TEXTING_STYLE
