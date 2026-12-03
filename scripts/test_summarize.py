"""Summarise one short paragraph with the local model and verify it."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.model_engine import ModelNotFoundError  # noqa: E402
from app.services.summarizer import summarize_text  # noqa: E402

SOURCE = """[Page 1]
On 12 March 2024, the Defence Acquisition Council accorded Acceptance of Necessity for 50 HF radios.
The estimated cost is Rs 18 crore.
Delivery is planned for June 2026.
"""


def main() -> None:
    try:
        result = summarize_text(SOURCE)
    except ModelNotFoundError as exc:
        raise SystemExit(str(exc)) from exc
    print("Summary:")
    print(result["summary"])
    print("Unsupported sentences:")
    for item in result["verification"]["unsupported"]:
        print(f"  - {item['sentence']} ({item['reason']})")
    if not result["summary"]:
        raise SystemExit("Empty summary.")
    print("Summarisation test finished.")


if __name__ == "__main__":
    main()
