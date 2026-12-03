"""Check that a summary stays inside the source text.

This is a basic check, not a proof. It rejects a sentence when the sentence
contains a number that is not in the source, or when most of its content
words are not in the source.
"""

from __future__ import annotations

import re

STOPWORDS = {
    "a", "an", "the", "of", "and", "to", "in", "for", "on", "with", "by", "from",
    "that", "this", "is", "was", "were", "be", "as", "at", "or", "it", "its",
    "are", "been", "their", "which", "into", "than", "then", "not", "no", "only",
    "may", "can", "will", "would", "should", "page", "excerpt", "summary",
    "insufficient", "evidence", "document", "states", "stated", "according",
    "these", "those", "also", "such", "per", "via", "within", "under", "over",
    "about", "after", "before", "between", "during", "there", "have", "has",
    "had", "but", "if", "they", "them", "his", "her", "who", "what", "when",
}

INSUFFICIENT = re.compile(r"insufficient evidence", re.IGNORECASE)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
WORD = re.compile(r"[a-zA-Z][a-zA-Z\-]{3,}")


def _numbers(text: str) -> list[str]:
    found = []
    for match in NUMBER.findall(text):
        found.append(match.replace(",", ""))
    return found


def _words(text: str) -> list[str]:
    return [match.group(0).lower() for match in WORD.finditer(text)]


def sentence_supported(sentence: str, source: str) -> tuple[bool, str]:
    stripped = sentence.strip()
    if not stripped:
        return False, "Empty sentence."
    if INSUFFICIENT.search(stripped):
        return True, "The model reported that the excerpt does not support a fact."
    source_fold = source.lower()
    source_numbers = set(_numbers(source))
    missing_numbers = [number for number in _numbers(stripped) if number not in source_numbers]
    if missing_numbers:
        return False, "Number(s) not in the source: " + ", ".join(missing_numbers)
    content = [word for word in _words(stripped) if word not in STOPWORDS]
    if not content:
        return False, "The sentence has no checkable content words."
    present = sum(1 for word in content if word in source_fold)
    ratio = present / len(content)
    if ratio < 0.5:
        return False, f"Only {present} of {len(content)} content words appear in the source."
    return True, "Numbers and most content words appear in the source."


def verify_summary(summary: str, source: str) -> dict:
    parts = [part.strip() for part in SENTENCE_SPLIT.split(summary or "") if part.strip()]
    # Also split bullet lines that do not end with punctuation.
    sentences: list[str] = []
    for part in parts:
        lines = [line.strip(" -\t") for line in part.splitlines() if line.strip()]
        if len(lines) > 1:
            sentences.extend(lines)
        else:
            sentences.append(part)
    kept = []
    removed = []
    for sentence in sentences:
        ok, reason = sentence_supported(sentence, source)
        item = {"sentence": sentence, "reason": reason}
        if ok:
            kept.append(item)
        else:
            removed.append(item)
    verified_text = " ".join(item["sentence"] for item in kept).strip()
    if not verified_text:
        verified_text = "Insufficient evidence in the uploaded document after factual checks."
    return {
        "verified_summary": verified_text,
        "supported": kept,
        "unsupported": removed,
        "supported_count": len(kept),
        "unsupported_count": len(removed),
    }
