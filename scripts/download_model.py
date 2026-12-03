"""Download the Qwen2.5-1.5B-Instruct Q4_K_M GGUF file once."""

from __future__ import annotations

import sys
from pathlib import Path

import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import get_settings  # noqa: E402

URL = (
    "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
    "qwen2.5-1.5b-instruct-q4_k_m.gguf"
)
MIN_BYTES = 900_000_000


def main() -> None:
    settings = get_settings()
    settings.model_dir.mkdir(parents=True, exist_ok=True)
    target = settings.model_path
    if target.is_file() and target.stat().st_size >= MIN_BYTES:
        print(f"Model already present: {target} ({target.stat().st_size} bytes)")
        return
    print(f"Downloading {URL}")
    print(f"Destination: {target}")
    temporary = target.with_suffix(target.suffix + ".part")

    def report(block: int, block_size: int, total: int) -> None:
        if total <= 0 or block % 200 != 0:
            return
        done = block * block_size
        print(f"  {done / 1_048_576:.0f} MB / {total / 1_048_576:.0f} MB", flush=True)

    urllib.request.urlretrieve(URL, temporary, reporthook=report)
    size = temporary.stat().st_size
    if size < MIN_BYTES:
        raise SystemExit(f"Download looks incomplete ({size} bytes): {temporary}")
    temporary.replace(target)
    print(f"Saved {target} ({size} bytes)")


if __name__ == "__main__":
    main()
