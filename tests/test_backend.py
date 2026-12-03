"""Unit tests that do not load the language model."""

import fitz
from fastapi.testclient import TestClient

from app.config import clamp_context_window
from app.main import app
from app.services.acronyms import resolve_acronyms
from app.services.model_engine import reset_engine
from app.services.pdf_extractor import extract_pdf
from app.services.summarizer import chunk_text
from app.services.verifier import verify_summary

client = TestClient(app)


def _pdf_with_header_and_body() -> bytes:
    document = fitz.open()
    for number in (1, 2, 3):
        page = document.new_page()
        page.insert_text((72, 36), "MINISTRY OF DEFENCE", fontsize=9)
        page.insert_text((72, 140), "Estimated cost is Rs 20 crore.", fontsize=12)
        page.insert_text((72, 180), "Acceptance of Necessity (AoN) was accorded on 12 March 2024.", fontsize=12)
        page.insert_text((470, 820), f"Page {number}", fontsize=9)
    data = document.tobytes()
    document.close()
    return data


def _scanned_pdf() -> bytes:
    document = fitz.open()
    page = document.new_page()
    pixmap = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 80, 40), 1)
    pixmap.set_rect(pixmap.irect, (20, 20, 20, 255))
    page.insert_image(fitz.Rect(72, 72, 200, 140), pixmap=pixmap)
    data = document.tobytes()
    document.close()
    return data


def test_context_window_limits():
    assert clamp_context_window(2048) == 2048
    assert clamp_context_window(4096) == 4096
    assert clamp_context_window(9000) == 4096
    assert clamp_context_window(100) == 512


def test_header_footer_removed_and_cost_kept():
    result = extract_pdf(_pdf_with_header_and_body())
    assert "20 crore" in result["full_text"]
    assert "12 March 2024" in result["full_text"]
    assert "ministry of defence" in result["removed_margin_lines"]
    assert result["page_count"] == 3
    full_text_without_labels = "\n".join(page["text"] for page in result["pages"]).lower()
    assert "page 1" not in full_text_without_labels


def test_scanned_page_reports_ocr():
    result = extract_pdf(_scanned_pdf())
    assert result["ocr_required"] is True
    assert result["warnings"]
    assert "OCR" in result["warnings"][0]


def test_rejects_non_pdf():
    try:
        extract_pdf(b"not a pdf")
    except ValueError as exc:
        assert "not a PDF" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_acronym_uses_context_and_unknown():
    resolved = resolve_acronyms("The L1 vendor quoted the lowest price.")
    l1 = next(item for item in resolved if item["key"] == "L1")
    assert l1["status"] == "resolved"
    assert l1["meaning"] == "first lowest bidder"
    unknown = resolve_acronyms("Copy the block into the L1 cache.")
    l1_unknown = next(item for item in unknown if item["key"] == "L1")
    assert l1_unknown["status"] == "unknown"
    assert l1_unknown["meaning"] == "UNKNOWN"


def test_document_definition_overrides_guess():
    found = resolve_acronyms("The committee defined Battle Damage Assessment (BDA) for this trial.")
    bda = next(item for item in found if item["key"] == "BDA")
    assert bda["meaning"] == "Battle Damage Assessment"
    assert bda["source"] == "Uploaded document"


def test_plain_words_are_not_flagged():
    found = resolve_acronyms("The ship or the boat will sail. See the PDF.")
    assert found == []


def test_verifier_rejects_invented_number():
    source = "On 12 March 2024 the cost is Rs 18 crore."
    checked = verify_summary("The cost is Rs 18 crore. The cost is Rs 999 crore.", source)
    assert checked["supported_count"] == 1
    assert checked["unsupported_count"] == 1
    assert "999" in checked["unsupported"][0]["reason"]


def test_verifier_allows_insufficient_evidence_statement():
    checked = verify_summary("Insufficient evidence in this excerpt.", "Short note.")
    assert checked["supported_count"] == 1


def test_chunking_keeps_all_text():
    text = "\n\n".join(f"[Page {index}] The quantity is {index}." for index in range(1, 8))
    chunks = chunk_text(text, 80)
    assert len(chunks) > 1
    combined = "\n".join(chunks)
    for index in range(1, 8):
        assert f"quantity is {index}" in combined


def test_upload_endpoint_extracts_acronym(monkeypatch):
    monkeypatch.setenv("MODEL_DIR", r"C:\missing-defence-model")
    reset_engine()
    response = client.post(
        "/api/documents",
        files={"file": ("note.pdf", _pdf_with_header_and_body(), "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert "20 crore" in body["full_text"]
    assert any(item["key"] == "AON" and item["status"] == "resolved" for item in body["acronyms"])
    summary = client.post(f"/api/documents/{body['document_id']}/summarize")
    assert summary.status_code == 503
    assert "model" in summary.json()["detail"].lower()
    reset_engine()


def test_rejects_oversize_upload(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    response = client.post(
        "/api/documents",
        files={"file": ("big.pdf", b"%PDF" + (b"a" * (2 * 1024 * 1024)), "application/pdf")},
    )
    assert response.status_code == 413
