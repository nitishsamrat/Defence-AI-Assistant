"""Local GGUF inference through llama-cpp-python.

PyTorch is not imported. If the weight file is missing, the caller gets a
clear error and nothing is sent to a cloud API.
"""

from __future__ import annotations

import threading

from app.config import Settings, get_settings


class ModelNotFoundError(FileNotFoundError):
    """Raised when the local GGUF file is not on disk."""


class LocalSummarizer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._llm = None
        self._lock = threading.Lock()

    @property
    def model_path(self):
        return self.settings.model_path

    def weights_available(self) -> bool:
        path = self.model_path
        return path.is_file() and path.stat().st_size > 100_000_000

    def status(self) -> dict:
        path = self.model_path
        return {
            "model_name": "Qwen2.5-1.5B-Instruct",
            "quantization": "Q4_K_M",
            "format": "GGUF",
            "parameters": "1.54B",
            "licence": "Apache-2.0",
            "runtime": "llama-cpp-python (llama.cpp, CPU only)",
            "n_ctx": self.settings.n_ctx,
            "n_threads": self.settings.n_threads,
            "path": str(path),
            "weights_present": self.weights_available(),
            "loaded": self._llm is not None,
            "pytorch_used": False,
            "cloud_api": False,
        }

    def load(self):
        if self._llm is not None:
            return self._llm
        if not self.weights_available():
            raise ModelNotFoundError(
                "Local model weights were not found at "
                f"{self.model_path}. Download them once with "
                "scripts/download_model.py and keep that file. "
                "This application does not fall back to a cloud API."
            )
        try:
            from llama_cpp import Llama
        except ImportError as exc:
            raise RuntimeError(
                "llama-cpp-python is not installed. Install backend requirements "
                "in the project virtual environment. Do not use a cloud API instead."
            ) from exc
        self._llm = Llama(
            model_path=str(self.model_path),
            n_ctx=self.settings.n_ctx,
            n_threads=self.settings.n_threads,
            n_batch=self.settings.n_batch,
            n_gpu_layers=0,
            use_mmap=True,
            use_mlock=False,
            verbose=False,
            logits_all=False,
            embedding=False,
        )
        return self._llm

    def complete(self, system: str, user: str, max_tokens: int | None = None) -> str:
        with self._lock:
            llm = self.load()
            limit = max_tokens or self.settings.max_new_tokens
            messages = [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ]
            try:
                result = llm.create_chat_completion(
                    messages=messages,
                    max_tokens=limit,
                    temperature=0.0,
                    seed=1,
                )
                return (result["choices"][0]["message"]["content"] or "").strip()
            except Exception:
                prompt = (
                    "<|im_start|>system\n"
                    + system
                    + "<|im_end|>\n<|im_start|>user\n"
                    + user
                    + "<|im_end|>\n<|im_start|>assistant\n"
                )
                result = llm.create_completion(
                    prompt=prompt,
                    max_tokens=limit,
                    temperature=0.0,
                    seed=1,
                    stop=["<|im_end|>"],
                )
                return (result["choices"][0]["text"] or "").strip()


_ENGINE: LocalSummarizer | None = None
_ENGINE_LOCK = threading.Lock()


def get_engine() -> LocalSummarizer:
    global _ENGINE
    with _ENGINE_LOCK:
        if _ENGINE is None:
            _ENGINE = LocalSummarizer(get_settings())
        return _ENGINE


def reset_engine() -> None:
    """Drop the cached engine. Used by tests so settings can change."""
    global _ENGINE
    with _ENGINE_LOCK:
        _ENGINE = None
