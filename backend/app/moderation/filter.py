"""
Rule-based anti-bullying content filter.

Applied to comments and DMs before they're persisted. Designed to be swapped
out or layered with an ML/LLM classifier later -- callers only depend on
``moderate_text`` and ``ModerationResult``, not on how the decision is made.
"""

import re
import unicodedata
from dataclasses import dataclass, field

from app.models import ModerationStatus
from app.moderation.wordlists import (
    LEET_MAP,
    MILD_INSULTS,
    TARGETED_HARASSMENT,
    THREATS_AND_SELF_HARM,
    load_extra_terms,
)

_REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")
_WHITESPACE_RE = re.compile(r"\s+")

_EXTRA_TERMS = load_extra_terms()
_BLOCK_TERMS = THREATS_AND_SELF_HARM | TARGETED_HARASSMENT | _EXTRA_TERMS["block"]
_FLAG_TERMS = MILD_INSULTS | _EXTRA_TERMS["flag"]


@dataclass
class ModerationResult:
    status: ModerationStatus
    reason: str | None = None
    matched_terms: list[str] = field(default_factory=list)


def _strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))


def _decode_leetspeak(text: str) -> str:
    return "".join(LEET_MAP.get(ch, ch) for ch in text)


def _collapse_repeats(text: str) -> str:
    # "youuuu suckkkk" -> "you suck"; keeps at most one repeated char.
    return _REPEATED_CHAR_RE.sub(r"\1", text)


def normalize(text: str) -> str:
    """Lowercase, strip accents/leetspeak/punctuation-spacing tricks, collapse repeats."""
    text = text.lower()
    text = _strip_accents(text)
    text = _decode_leetspeak(text)
    text = _NON_ALNUM_RE.sub(" ", text)
    text = _WHITESPACE_RE.sub(" ", text).strip()
    text = _collapse_repeats(text)
    return text


def _despaced(text: str) -> str:
    """Removes all whitespace, catching 'k i l l' / 'k.i.l.l' style evasion."""
    return text.replace(" ", "")


def _shouting_ratio(original: str) -> float:
    letters = [c for c in original if c.isalpha()]
    if len(letters) < 6:
        return 0.0
    upper = sum(1 for c in letters if c.isupper())
    return upper / len(letters)


def _find_matches(normalized_text: str, despaced_text: str, terms: set[str]) -> list[str]:
    matches = []
    for term in terms:
        pattern = r"\b" + re.escape(term) + r"\b"
        if re.search(pattern, normalized_text):
            matches.append(term)
        elif term.replace(" ", "") in despaced_text:
            matches.append(term)
    return matches


def moderate_text(text: str) -> ModerationResult:
    normalized_text = normalize(text)
    despaced_text = _despaced(normalized_text)

    block_matches = _find_matches(normalized_text, despaced_text, _BLOCK_TERMS)
    if block_matches:
        return ModerationResult(
            status=ModerationStatus.BLOCKED,
            reason="targeted harassment or threat/self-harm phrase detected",
            matched_terms=block_matches,
        )

    flag_matches = _find_matches(normalized_text, despaced_text, _FLAG_TERMS)
    shouting = _shouting_ratio(text) > 0.7

    if len(flag_matches) >= 2 or (flag_matches and shouting):
        return ModerationResult(
            status=ModerationStatus.BLOCKED,
            reason="repeated or emphasized insults directed at a target",
            matched_terms=flag_matches,
        )

    if flag_matches:
        return ModerationResult(
            status=ModerationStatus.FLAGGED,
            reason="possible mild insult, queued for human review",
            matched_terms=flag_matches,
        )

    return ModerationResult(status=ModerationStatus.ALLOWED)
