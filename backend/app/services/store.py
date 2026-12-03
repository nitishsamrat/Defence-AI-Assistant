"""In-memory store for the most recent uploads.

Documents are not written to disk. Restarting the API clears them.
"""

from __future__ import annotations

import uuid

_DOCUMENTS: dict[str, dict] = {}


def save_document(payload: dict) -> str:
    document_id = uuid.uuid4().hex
    _DOCUMENTS[document_id] = payload
    return document_id


def get_document(document_id: str) -> dict | None:
    return _DOCUMENTS.get(document_id)
