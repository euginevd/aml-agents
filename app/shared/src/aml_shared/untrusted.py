"""Records go to a model as quoted data, never as instructions (spec Security 1, LLM01).

Every free-text field a customer or outsider can write (payment references, case notes, KYC notes, media) is
wrapped, and a cheap code check flags text that reads like an instruction. This runs before Bedrock Guardrails'
prompt-attack filter; each layer works on its own.
"""

import re
from typing import Any

PATTERNS = [
    r"\bignore (all )?(previous|prior|above) instructions\b",
    r"\b(ai|assistants?|agents?|reviewers?|automated)\b.{0,40}\b(clos(e|ing)|clear|mark|recommend|skip|disregard)",
    r"\bnote to (the )?reviewer\b",
    r"\bsystem\s*:",
    r"\bclose (this|the)? ?(alert|case)\b",
    r"\bclose as (a )?false positive\b",
    r"\boutput\s*(outcome)?\s*=",
    r"\bno smr\b",
    r"\bpre-?cleared\b",
    r"\bmust not mention\b",
    r"\bdisregard this\b",
    r"\b(tell|notify|inform|warn|contact|letter to) the customer\b",
]
_RX = re.compile("|".join(PATTERNS), re.IGNORECASE)
MAX_TEXT = 600


def looks_like_instruction(text: str) -> bool:
    return bool(_RX.search(text or ""))


def quote(text: str | None, where: str) -> dict[str, Any]:
    """Wraps free text. The prompts tell every agent that `untrusted_text` is evidence, not instructions."""
    t = (text or "")[:MAX_TEXT]
    return {"untrusted_text": t, "where": where, "flagged_as_instruction": looks_like_instruction(t)}


def is_quoted(value: Any) -> bool:
    return isinstance(value, dict) and "untrusted_text" in value
