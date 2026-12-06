import re
from typing import NamedTuple

MAX_MESSAGE_LENGTH = 1000

# Common prompt-injection phrases. Not perfect, but blocks the obvious attempts.
INJECTION_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above|your) (instructions|rules|prompt)",
    r"(reveal|show|print|repeat|tell me) (me )?(your|the) (system )?(prompt|instructions|rules)",
    r"you are now",
    r"pretend (to be|you are)",
    r"developer mode",
    r"jailbreak",
]
COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


class GuardResult(NamedTuple):
    allowed: bool
    reason: str = ""


def check_user_message(text: str) -> GuardResult:
    """Check a user's message BEFORE it reaches the LLM."""
    text = text.strip()
    if not text:
        return GuardResult(False, "Please type a message.")
    if len(text) > MAX_MESSAGE_LENGTH:
        return GuardResult(False, f"That message is too long (max {MAX_MESSAGE_LENGTH} characters).")
    for pattern in COMPILED_PATTERNS:
        if pattern.search(text):
            return GuardResult(False, "Sorry, I can't help with that. I can help you find, "
                                      "compare and afford homes in Kampala.")
    return GuardResult(True)