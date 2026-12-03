"""Extract text, headings and tables from PDFs with PyMuPDF.

Scanned pages are detected and reported. This app does not include OCR.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict

import fitz

PAGE_NUMBER = re.compile(
    r"^(?:page\s*)?\d{1,4}(?:\s*(?:of|/)\s*\d{1,4})?$|^[-–—]\s*\d{1,4}\s*[-–—]$",
    re.IGNORECASE,
)
BANNER = {
    "restricted",
    "confidential",
    "unclassified",
    "secret",
    "government of india",
    "ministry of defence",
    "ministry of defense",
}


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _page_lines(page: fitz.Page) -> list[dict]:
    raw = page.get_text("dict")
    lines: list[dict] = []
    for block in raw.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            spans = line.get("spans") or []
            text = "".join(span.get("text", "") for span in spans).strip()
            if not text:
                continue
            size = max((span.get("size", 0) for span in spans), default=0)
            bbox = line.get("bbox", (0, 0, 0, 0))
            lines.append({"text": text, "size": size, "bbox": bbox})
    return lines


def _tables(page: fitz.Page) -> list[list[list[str]]]:
    finder = getattr(page, "find_tables", None)
    if finder is None:
        return []
    try:
        found = finder()
    except Exception:
        return []
    tables = getattr(found, "tables", None)
    if tables is None:
        tables = list(found) if found is not None else []
    extracted: list[list[list[str]]] = []
    for table in tables:
        try:
            rows = table.extract() or []
        except Exception:
            continue
        clean_rows = []
        for row in rows:
            cells = [re.sub(r"\s+", " ", (cell or "")).strip() for cell in row]
            if any(cells):
                clean_rows.append(cells)
        if clean_rows:
            extracted.append(clean_rows)
    return extracted


def _margin_keys_to_drop(pages: list[dict]) -> set[str]:
    if not pages:
        return set()
    counts: Counter[str] = Counter()
    for page in pages:
        height = page["height"] or 1
        seen: set[str] = set()
        for line in page["lines"]:
            key = _normalise(line["text"])
            if not key or key in seen:
                continue
            y0 = line["bbox"][1]
            in_margin = y0 < height * 0.12 or y0 > height * 0.88
            if not in_margin:
                continue
            seen.add(key)
            counts[key] += 1
    threshold = max(2, int(len(pages) * 0.5 + 0.999))
    # A one-page file has no repeated header to compare. Leave it unchanged.
    if len(pages) < 2:
        return set()
    drop: set[str] = set()
    for key, count in counts.items():
        if count < threshold:
            continue
        if PAGE_NUMBER.match(key) or key in BANNER:
            drop.add(key)
            continue
        has_year_or_quantity = bool(re.search(r"\d{3,}", key))
        if len(key) <= 40 and not has_year_or_quantity:
            drop.add(key)
    return drop


def _dedupe_consecutive(lines: list[dict]) -> list[dict]:
    kept: list[dict] = []
    previous = None
    for line in lines:
        key = _normalise(line["text"])
        if key and key == previous:
            continue
        kept.append(line)
        previous = key
    return kept


def _headings(lines: list[dict], page_number: int) -> list[dict]:
    if not lines:
        return []
    sizes = [line["size"] for line in lines if len(line["text"]) > 40] or [
        line["size"] for line in lines
    ]
    sizes_sorted = sorted(sizes)
    median = sizes_sorted[len(sizes_sorted) // 2]
    headings = []
    for line in lines:
        text = line["text"].strip()
        if line["size"] >= median + 1.2 and 2 <= len(text) <= 140:
            headings.append({"page": page_number, "text": text, "font_size": round(line["size"], 1)})
    return headings


def _is_scanned(page: fitz.Page, lines: list[dict]) -> bool:
    letters = sum(1 for line in lines for ch in line["text"] if ch.isalnum())
    if letters >= 30:
        return False
    images = page.get_images(full=True) or []
    drawings = []
    try:
        drawings = page.get_drawings() or []
    except Exception:
        drawings = []
    return bool(images or drawings or letters == 0)


def extract_pdf(data: bytes) -> dict:
    if not data.startswith(b"%PDF"):
        raise ValueError("The file is not a PDF. The upload must start with the %PDF header.")
    try:
        document = fitz.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"PyMuPDF could not open this PDF: {exc}") from exc

    pages: list[dict] = []
    try:
        if document.page_count == 0:
            raise ValueError("The PDF has no pages.")
        for index, page in enumerate(document, start=1):
            lines = _page_lines(page)
            pages.append(
                {
                    "page": index,
                    "height": float(page.rect.height),
                    "lines": lines,
                    "tables": _tables(page),
                    "scanned": _is_scanned(page, lines),
                }
            )
    finally:
        document.close()

    drop_keys = _margin_keys_to_drop(pages)
    cleaned_pages = []
    removed_notes = sorted(drop_keys)
    for page in pages:
        kept = []
        for line in page["lines"]:
            key = _normalise(line["text"])
            if key in drop_keys:
                continue
            if PAGE_NUMBER.match(key):
                height = page["height"] or 1
                y0 = line["bbox"][1]
                if y0 < height * 0.12 or y0 > height * 0.88:
                    continue
            kept.append(line)
        kept = _dedupe_consecutive(kept)
        text = "\n".join(line["text"] for line in kept).strip()
        headings = _headings(kept, page["page"])
        cleaned_pages.append(
            {
                "page": page["page"],
                "text": text,
                "headings": headings,
                "tables": page["tables"],
                "ocr_required": page["scanned"] and not text,
                "char_count": len(text),
            }
        )

    ocr_pages = [page["page"] for page in cleaned_pages if page["ocr_required"]]
    full_parts = []
    for page in cleaned_pages:
        if page["text"]:
            full_parts.append(f"[Page {page['page']}]\n{page['text']}")
        for table_index, table in enumerate(page["tables"], start=1):
            rendered = "\n".join(" | ".join(row) for row in table)
            full_parts.append(f"[Table page {page['page']} #{table_index}]\n{rendered}")
    full_text = "\n\n".join(full_parts).strip()

    warnings = []
    if ocr_pages:
        warnings.append(
            "OCR is required for page(s) "
            + ", ".join(str(number) for number in ocr_pages)
            + " but OCR is not installed. Those pages were not read as text."
        )
    if not full_text:
        warnings.append("No text could be extracted. If this is a scan, OCR is required and unavailable.")

    return {
        "page_count": len(cleaned_pages),
        "pages": cleaned_pages,
        "full_text": full_text,
        "warnings": warnings,
        "removed_margin_lines": removed_notes,
        "ocr_required": bool(ocr_pages) or not full_text,
    }
