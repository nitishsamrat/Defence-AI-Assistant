"""Resolve defence procurement acronyms from a fixed public lexicon.

The lexicon is not applied by blind replacement. A short or ambiguous term is
returned as UNKNOWN unless the surrounding words support one verified meaning.
A definition written in the document itself is preferred when it is a real phrase.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache

from app.config import get_settings

ACRONYM = r"(?:M-ToT|MToT|L[1-3]|[A-Z][a-z][A-Z][A-Za-z]{0,5}|[A-Z]{2,8})"
TOKEN = re.compile(rf"\b(?:{ACRONYM})\b")
DOC_BEFORE = re.compile(
    rf"\b([A-Z][a-z]+(?:\s+(?:of|the|and|for|a|an|&|[A-Z][a-z]+)){{1,8}})\s*\(({ACRONYM})\)"
)
DOC_AFTER = re.compile(
    rf"\b({ACRONYM})\b\s*\(([A-Z][a-z]+(?:\s+[A-Za-z&]+){{1,10}})\)"
)


def _has_phrase(text: str, phrase: str) -> bool:
    """Match a keyword, and a simple trailing plural for single words."""
    lowered = phrase.lower()
    if " " in lowered or "-" in lowered:
        return re.search(rf"\b{re.escape(lowered)}\b", text) is not None
    return re.search(rf"\b{re.escape(lowered)}s?\b", text) is not None


@lru_cache(maxsize=1)
def load_lexicon() -> dict:
    path = get_settings().acronym_path
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    entries = {}
    for item in data["entries"]:
        entries[item["key"]] = item
    return {"source_note": data.get("source_note", ""), "entries": entries}


def _window(text: str, start: int, end: int, radius: int = 180) -> str:
    left = max(0, start - radius)
    right = min(len(text), end + radius)
    snippet = text[left:right].replace("\n", " ")
    snippet = re.sub(r"\s+", " ", snippet).strip()
    return snippet


def _score(expansion: dict, context: str) -> int | None:
    folded = context.lower()
    for word in expansion.get("negative_keywords", []):
        if _has_phrase(folded, word):
            return None
    keywords = [word.lower() for word in expansion.get("keywords", [])]
    hits = sum(1 for word in keywords if _has_phrase(folded, word))
    if expansion.get("require_keyword") and hits == 0:
        return None
    return hits


def _lookup_key(token: str, entries: dict) -> str | None:
    key = token.upper().replace("-", "")
    if key in entries:
        return key
    if len(key) >= 4 and key.endswith("S") and key[:-1] in entries:
        return key[:-1]
    return None


def _best_expansion(entry: dict, context: str) -> dict | None:
    ranked = []
    for expansion in entry["expansions"]:
        score = _score(expansion, context)
        if score is None:
            continue
        ranked.append((score, expansion))
    if not ranked:
        return None
    ranked.sort(key=lambda item: item[0], reverse=True)
    top_score = ranked[0][0]
    tied = [item[1] for item in ranked if item[0] == top_score]
    if len(tied) > 1 and top_score == 0:
        return None
    if len(tied) > 1:
        meanings = {item["meaning"] for item in tied}
        if len(meanings) > 1:
            return None
    return ranked[0][1]


def _add_candidate(groups: dict, key: str, surface: str, context: str, page: int | None) -> None:
    bucket = groups.setdefault(key, [])
    bucket.append({"surface": surface, "context": context, "page": page})


def resolve_acronyms(text: str, page: int | None = None) -> list[dict]:
    """Resolve acronyms in one text block. Page is optional."""
    return resolve_document([{"page": page, "text": text}])


def resolve_document(pages: list[dict]) -> list[dict]:
    lexicon = load_lexicon()
    entries = lexicon["entries"]
    document_defined: dict[str, dict] = {}
    groups: dict[str, list[dict]] = {}

    for page in pages:
        text = page.get("text") or ""
        page_number = page.get("page")
        for match in DOC_BEFORE.finditer(text):
            meaning = re.sub(r"\s+", " ", match.group(1)).strip(" .:-")
            token = match.group(2)
            key = _lookup_key(token, entries) or token.upper().replace("-", "")
            document_defined[key] = {
                "surface": token,
                "meaning": meaning,
                "context": _window(text, match.start(), match.end()),
                "page": page_number,
            }
        for match in DOC_AFTER.finditer(text):
            token = match.group(1)
            meaning = re.sub(r"\s+", " ", match.group(2)).strip(" .:-")
            if len(meaning.split()) < 2:
                continue
            key = _lookup_key(token, entries) or token.upper().replace("-", "")
            document_defined.setdefault(
                key,
                {
                    "surface": token,
                    "meaning": meaning,
                    "context": _window(text, match.start(), match.end()),
                    "page": page_number,
                },
            )
        for match in TOKEN.finditer(text):
            token = match.group(0)
            key = _lookup_key(token, entries)
            if key is None:
                continue
            _add_candidate(
                groups,
                key,
                token,
                _window(text, match.start(), match.end()),
                page_number,
            )

    results = []
    seen = set(document_defined) | set(groups)
    for key in sorted(seen):
        if key in document_defined:
            item = document_defined[key]
            entry = entries.get(key)
            note = ""
            if entry:
                lexicon_meaning = entry["expansions"][0]["meaning"]
                if lexicon_meaning.lower() != item["meaning"].lower():
                    note = f"Lexicon meaning differs: {lexicon_meaning}."
            results.append(
                {
                    "acronym": item["surface"],
                    "key": key,
                    "meaning": item["meaning"],
                    "status": "resolved",
                    "source": "Uploaded document",
                    "source_url": None,
                    "context": item["context"],
                    "page": item["page"],
                    "reason": note or "The document writes the expansion next to the acronym.",
                }
            )
            continue
        entry = entries[key]
        contexts = groups.get(key, [])
        chosen = None
        chosen_context = contexts[0] if contexts else {"context": "", "page": None, "surface": entry["display"]}
        for candidate in contexts:
            expansion = _best_expansion(entry, candidate["context"])
            if expansion is None:
                continue
            score = _score(expansion, candidate["context"]) or 0
            if chosen is None or score > chosen[0]:
                chosen = (score, expansion, candidate)
        if chosen is None:
            results.append(
                {
                    "acronym": chosen_context["surface"],
                    "key": key,
                    "meaning": "UNKNOWN",
                    "status": "unknown",
                    "source": None,
                    "source_url": None,
                    "context": chosen_context["context"],
                    "page": chosen_context["page"],
                    "reason": "No verified meaning is supported by the surrounding words.",
                }
            )
            continue
        expansion = chosen[1]
        candidate = chosen[2]
        results.append(
            {
                "acronym": entry["display"],
                "key": key,
                "meaning": expansion["meaning"],
                "status": "resolved",
                "source": expansion["source"],
                "source_url": expansion.get("source_url"),
                "context": candidate["context"],
                "page": candidate["page"],
                "reason": "The surrounding words support this lexicon entry.",
            }
        )
    return results
