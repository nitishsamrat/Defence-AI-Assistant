"""Runtime settings. Values come from the environment and the project .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc


def clamp_context_window(value: int) -> int:
    """Allow 512 to 4096 tokens. The default used by .env.example is 2048."""
    if value < 512:
        return 512
    if value > 4096:
        return 4096
    return value


@dataclass(frozen=True)
class Settings:
    project_root: Path
    model_dir: Path
    model_filename: str
    n_ctx: int
    n_threads: int
    n_batch: int
    max_new_tokens: int
    chunk_chars: int
    max_upload_bytes: int
    host: str
    port: int
    acronym_path: Path

    @property
    def model_path(self) -> Path:
        return self.model_dir / self.model_filename


def get_settings() -> Settings:
    model_dir = Path(os.getenv("MODEL_DIR", r"C:\Users\nitis\defence-ai-models"))
    n_ctx = clamp_context_window(_int_env("N_CTX", 2048))
    n_batch = max(8, _int_env("N_BATCH", 128))
    if n_batch > n_ctx:
        n_batch = n_ctx
    threads = _int_env("N_THREADS", 4)
    if threads < 1:
        threads = 1
    return Settings(
        project_root=PROJECT_ROOT,
        model_dir=model_dir,
        model_filename=os.getenv("MODEL_FILENAME", "qwen2.5-1.5b-instruct-q4_k_m.gguf"),
        n_ctx=n_ctx,
        n_threads=threads,
        n_batch=n_batch,
        max_new_tokens=max(32, min(512, _int_env("MAX_NEW_TOKENS", 256))),
        chunk_chars=max(600, min(4000, _int_env("CHUNK_CHARS", 1800))),
        max_upload_bytes=max(1, _int_env("MAX_UPLOAD_MB", 15)) * 1024 * 1024,
        host=os.getenv("HOST", "127.0.0.1"),
        port=_int_env("PORT", 8000),
        acronym_path=PROJECT_ROOT / "data" / "acronyms" / "defence_procurement_acronyms.json",
    )
