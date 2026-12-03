"""Load the local GGUF model and ask it for a one-word reply.

Run this before the frontend. It fails with a clear message if the weights
are missing. It does not contact a cloud model API.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.model_engine import ModelNotFoundError, get_engine  # noqa: E402


def main() -> None:
    engine = get_engine()
    print("Model status before load:")
    for key, value in engine.status().items():
        print(f"  {key}: {value}")
    try:
        text = engine.complete(
            "You reply with exactly one word and nothing else.",
            "Reply with the single word READY.",
            max_tokens=16,
        )
    except ModelNotFoundError as exc:
        raise SystemExit(str(exc)) from exc
    print("Model reply:")
    print(text)
    if not text:
        raise SystemExit("The model returned an empty reply.")
    print("Model load test passed.")


if __name__ == "__main__":
    main()
