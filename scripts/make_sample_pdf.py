"""Create a small text PDF the interface can use for a manual trial."""

from __future__ import annotations

import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "samples" / "sample_procurement.pdf"


def draw_table(page: fitz.Page, origin: tuple[float, float], rows: list[list[str]]) -> None:
    x, y = origin
    col_w = 160
    row_h = 22
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            rect = fitz.Rect(x + c * col_w, y + r * row_h, x + (c + 1) * col_w, y + (r + 1) * row_h)
            page.draw_rect(rect)
            page.insert_textbox(rect + (4, 4, -4, -4), cell, fontsize=10)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()
    for page_number in (1, 2):
        page = doc.new_page()
        page.insert_text((72, 36), "MINISTRY OF DEFENCE", fontsize=9)
        page.insert_text((480, 820), f"Page {page_number}", fontsize=9)
        if page_number == 1:
            page.insert_text((72, 90), "Procurement note", fontsize=16)
            body = (
                "On 12 March 2024, the Defence Acquisition Council accorded Acceptance of Necessity (AoN) "
                "for 50 HF radios. The estimated cost is Rs 18 crore. Delivery is planned for June 2026. "
                "The OEM must provide Transfer of Technology (ToT). The L1 vendor is the first lowest bidder "
                "after commercial quotes. The GSQR qualitative requirements set the radio range parameter."
            )
            page.insert_textbox(fitz.Rect(72, 120, 540, 280), body, fontsize=12)
            draw_table(
                page,
                (72, 300),
                [["Item", "Quantity"], ["HF radio", "50"], ["Warranty", "2 years"]],
            )
        else:
            page.insert_text((72, 90), "Trial note", fontsize=16)
            page.insert_textbox(
                fitz.Rect(72, 120, 540, 320),
                "Field Evaluation Trials will follow the approved SQR. "
                "Scan the QR code on the packing slip for the courier. "
                "That QR code is not a qualitative requirement.",
                fontsize=12,
            )
    doc.save(OUT)
    doc.close()
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
