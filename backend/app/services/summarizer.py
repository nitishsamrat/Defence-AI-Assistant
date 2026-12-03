"""Chunk a long document and summarise it with the local SLM.

The model sees one small chunk at a time. A checker then drops sentences
that introduce numbers or wording the source does not contain.
"""

from __future__ import annotations

import re

from app.config import get_settings
from app.services.model_engine import ModelNotFoundError, get_engine
from app.services.verifier import verify_summary

SYSTEM_PROMPT = """You summarise defence procurement excerpts.
Rules:
- Use only facts written in the excerpt.
- Do not add names, dates, quantities, costs, or requirements that are not in the excerpt.
- Keep names, dates, quantities, and technical requirements that are in the excerpt.
- End every bullet with the page label copied from the excerpt, such as [Page 2].
- If the excerpt has no concrete fact, reply with exactly: Insufficient evidence in this excerpt.
- Write at most 6 short bullets.
"""


def chunk_text(text: str, chunk_chars: int) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    if not paragraphs:
        return []
    chunks: list[str] = []
    current: list[str] = []
    size = 0
    for paragraph in paragraphs:
        pieces = _split_long(paragraph, chunk_chars)
        for piece in pieces:
            extra = len(piece) + 2
            if current and size + extra > chunk_chars:
                chunks.append("\n\n".join(current))
                current = [piece]
                size = len(piece)
            else:
                current.append(piece)
                size += extra
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def _split_long(paragraph: str, chunk_chars: int) -> list[str]:
    if len(paragraph) <= chunk_chars:
        return [paragraph]
    sentences = re.split(r"(?<=[.!?])\s+", paragraph)
    pieces: list[str] = []
    current = ""
    for sentence in sentences:
        if len(sentence) > chunk_chars:
            if current:
                pieces.append(current)
                current = ""
            for start in range(0, len(sentence), chunk_chars):
                pieces.append(sentence[start : start + chunk_chars])
            continue
        if current and len(current) + 1 + len(sentence) > chunk_chars:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)
    return pieces


def summarize_text(full_text: str, warnings: list[str] | None = None) -> dict:
    warnings = list(warnings or [])
    settings = get_settings()
    text = (full_text or "").strip()
    if not text:
        return {
            "summary": "Insufficient evidence in the uploaded document. No extractable text was available.",
            "chunk_count": 0,
            "chunks": [],
            "verification": {
                "verified_summary": "Insufficient evidence in the uploaded document. No extractable text was available.",
                "supported": [],
                "unsupported": [],
                "supported_count": 0,
                "unsupported_count": 0,
            },
            "warnings": warnings,
            "model": get_engine().status(),
        }

    engine = get_engine()
    if not engine.weights_available():
        raise ModelNotFoundError(
            "Local model weights were not found at "
            f"{engine.model_path}. Run scripts/download_model.py once. "
            "Summarisation was not sent to any cloud API."
        )

    chunks = chunk_text(text, settings.chunk_chars)
    chunk_outputs = []
    for index, chunk in enumerate(chunks, start=1):
        raw = engine.complete(
            SYSTEM_PROMPT,
            "Excerpt:\n" + chunk,
        )
        checked = verify_summary(raw, chunk)
        chunk_outputs.append(
            {
                "index": index,
                "chars": len(chunk),
                "model_output": raw,
                "verified_summary": checked["verified_summary"],
                "unsupported": checked["unsupported"],
            }
        )

    combined_raw = "\n".join(item["verified_summary"] for item in chunk_outputs)
    # Check the stitched summary against the whole document, not only one chunk.
    verification = verify_summary(combined_raw, text)
    summary = verification["verified_summary"]
    if verification["unsupported_count"]:
        warnings.append(
            f"{verification['unsupported_count']} summary sentence(s) were removed "
            "because a number or most of the wording was not in the source text."
        )
    return {
        "summary": summary,
        "chunk_count": len(chunks),
        "chunks": chunk_outputs,
        "verification": verification,
        "warnings": warnings,
        "model": engine.status(),
    }
