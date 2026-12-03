"""HTTP endpoints. Model calls stay in the services package."""

from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import get_settings
from app.services.acronyms import resolve_document
from app.services.model_engine import ModelNotFoundError, get_engine
from app.services.pdf_extractor import extract_pdf
from app.services.store import get_document, save_document
from app.services.summarizer import summarize_text

router = APIRouter()


@router.get("/health")
def health() -> dict:
    engine = get_engine()
    return {
        "status": "ok",
        "service": "Defence AI Assistant",
        "model": engine.status(),
    }


@router.post("/documents")
async def upload_document(file: UploadFile = File(...)) -> dict:
    settings = get_settings()
    filename = file.filename or "upload.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a .pdf file.")
    data = await file.read(settings.max_upload_bytes + 1)
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(data) > settings.max_upload_bytes:
        limit_mb = settings.max_upload_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=413,
            detail=f"The file is larger than the {limit_mb} MB limit.",
        )
    try:
        extracted = extract_pdf(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    pages_for_acronyms = []
    for page in extracted["pages"]:
        parts = [page["text"]]
        for table in page["tables"]:
            parts.append("\n".join(" | ".join(row) for row in table))
        blob = "\n".join(part for part in parts if part).strip()
        if blob:
            pages_for_acronyms.append({"page": page["page"], "text": blob})
    acronyms = resolve_document(pages_for_acronyms)
    document_id = save_document(
        {
            "filename": filename,
            "full_text": extracted["full_text"],
            "warnings": extracted["warnings"],
        }
    )
    return {
        "document_id": document_id,
        "filename": filename,
        "page_count": extracted["page_count"],
        "pages": extracted["pages"],
        "full_text": extracted["full_text"],
        "warnings": extracted["warnings"],
        "removed_margin_lines": extracted["removed_margin_lines"],
        "ocr_required": extracted["ocr_required"],
        "acronyms": acronyms,
    }


@router.post("/documents/{document_id}/summarize")
def summarize_document(document_id: str) -> dict:
    document = get_document(document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Unknown document id. Upload the PDF again.")
    try:
        result = summarize_text(document["full_text"], document.get("warnings"))
    except ModelNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {"document_id": document_id, "filename": document["filename"], **result}
