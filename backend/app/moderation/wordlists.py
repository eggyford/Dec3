"""
Seed term lists for the rule-based moderation filter.

These are starter lists for common bullying patterns, not a complete
harassment/hate-speech corpus. Slurs and an exhaustive profanity list are
intentionally NOT hardcoded here -- that kind of list should be sourced from
a maintained, licensed provider (e.g. a trust & safety vendor list) or
curated by your moderation team, and loaded at runtime via
EXTRA_TERMS_PATH below so it can be updated without a code deploy.

Every phrase is matched against normalized text (lowercased, accents
stripped, leetspeak decoded, repeated characters collapsed), so list
entries should be written in their plain, canonical form.
"""

import os

# Zero-tolerance: threats of violence and self-harm encouragement.
# Always BLOCK, regardless of surrounding context.
THREATS_AND_SELF_HARM: set[str] = {
    "kill yourself",
    "kys",
    "go kill yourself",
    "you should kill yourself",
    "go die",
    "you should die",
    "hope you die",
    "i will kill you",
    "i'm going to kill you",
    "i will find you",
    "i will hurt you",
    "end your life",
    "nobody would miss you",
}

# Directed harassment phrases -- targets a person's worth/belonging.
# BLOCK by default; these are specific enough that false positives are rare.
TARGETED_HARASSMENT: set[str] = {
    "nobody likes you",
    "everyone hates you",
    "you have no friends",
    "you're worthless",
    "you are worthless",
    "you're pathetic",
    "you are pathetic",
    "no one wants you here",
    "you don't belong here",
    "delete your account",
}

# Milder insults -- FLAG for human review rather than auto-block, since
# these are common enough in casual banter that outright blocking causes
# too many false positives. Repeated or combined use escalates to BLOCK.
MILD_INSULTS: set[str] = {
    "idiot",
    "stupid",
    "loser",
    "pathetic",
    "worthless",
    "ugly",
    "freak",
    "dumb",
    "moron",
    "clown",
    "trash",
    "garbage",
    "loser",
}

# Leetspeak / common substitution decoding, applied before matching.
LEET_MAP: dict[str, str] = {
    "0": "o",
    "1": "i",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "8": "b",
    "@": "a",
    "$": "s",
    "!": "i",
}


def load_extra_terms() -> dict[str, set[str]]:
    """
    Optionally load additional terms from an external file, one per line,
    formatted as ``severity:phrase`` (severity is one of block/flag).
    Configure the path via the EXTRA_TERMS_PATH env var. This is the
    intended place to plug in a licensed slur/profanity list without
    touching source code.
    """
    path = os.environ.get("MODERATION_EXTRA_TERMS_PATH")
    extra: dict[str, set[str]] = {"block": set(), "flag": set()}
    if not path or not os.path.isfile(path):
        return extra

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            severity, _, phrase = line.partition(":")
            severity = severity.strip().lower()
            phrase = phrase.strip().lower()
            if severity in extra and phrase:
                extra[severity].add(phrase)
    return extra
