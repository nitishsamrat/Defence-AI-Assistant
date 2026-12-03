# Defence AI Assistant

Local Windows prototype for extracting text from defence procurement PDFs, resolving acronyms from a fixed DAP 2020-based lexicon, and generating a factual summary with a local GGUF model.

## What it does

- **PDF extraction**: PyMuPDF extracts page text/headings/tables, removes repeated headers/footers/page numbers, and reports scanned/OCR-required pages.
- **Acronym expansion**: Matches acronyms against `data/acronyms/defence_procurement_acronyms.json`. Uses document definitions and surrounding context; returns `UNKNOWN` when evidence is insufficient. It does not guess meanings.
- **Summarization**: Chunks long text and summarizes with a local Qwen2.5-1.5B-Instruct GGUF model through `llama-cpp-python` (CPU-only). A verifier removes unsupported sentences/numbers not grounded in source text.
- **No cloud AI**: Inference is local. No paid APIs or external AI services.

## Tested environment

- Windows 11, 64-bit
- Python 3.11.9
- AMD Ryzen 5, 8 GB RAM, no dedicated GPU
- Model: `qwen2.5-1.5b-instruct-q4_k_m.gguf` (Q4_K_M, ~1.1 GB)

## Backend setup (Windows, Python 3.11, CPU)

1. Create/activate the existing virtual environment (do not recreate unless broken):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version   # should be Python 3.11.x
```

2. Install dependencies using the documented reproducible method:

```powershell
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
```

`requirements.txt` pins `llama-cpp-python==0.3.2` and includes the CPU wheel index:

```text
--extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
llama-cpp-python==0.3.2
```

**Why 0.3.2 on this tested hardware:** on the tested Windows/Python 3.11/AMD Ryzen 5 machine, `0.3.2` installed from the abetlen CPU wheel index and successfully loaded/ran the local Qwen GGUF model. `0.3.16` had no prebuilt Windows wheel on PyPI and failed to build without MSVC/CMake/nmake. `0.3.38` installed but crashed during model load with illegal instruction `0xC000001D` on this CPU. This is a hardware-specific compatibility note, **not a guarantee for every OS/CPU**. If you are on different hardware, use a compatible `llama-cpp-python` CPU wheel/build and verify with the model-load test before use.

3. Configure environment:

```powershell
copy .env.example .env
```

Check `.env`:

- `MODEL_DIR=C:\Users\nitis\defence-ai-models`
- `MODEL_FILENAME=qwen2.5-1.5b-instruct-q4_k_m.gguf`
- `N_CTX=2048` (allowed 512-4096)

4. Model file: do **not** redownload if it already exists at `MODEL_DIR`. If missing, download once:

```powershell
.\.venv\Scripts\python scripts\download_model.py
```

## Run

Backend:

```powershell
.\.venv\Scripts\python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Frontend (separate terminal):

```powershell
cd frontend
npm install
npm run dev
```

## Tests

Backend unit/API tests (no model load):

```powershell
.\.venv\Scripts\python -m pytest tests/test_backend.py -q
```

Local model smoke test (loads real GGUF, CPU-only):

```powershell
.\.venv\Scripts\python scripts\test_model_load.py
.\.venv\Scripts\python scripts\test_summarize.py
```

## Held-out evaluation

The project includes 100 hand-authored synthetic evaluation items: 50 acronym cases and 50 summarisation excerpts. Run the scoring scripts from the repository root:

```powershell
.\.venv\Scripts\python scripts\evaluate_acronyms.py
.\.venv\Scripts\python scripts\evaluate_summaries.py
```

See [data/eval/README.md](data/eval/README.md) for the measured results, failure analysis, dataset provenance, and metric limitations. Detailed per-item reports are written to `data/eval/results/`.

## Data, licence, and limitations

- **Acronym lexicon**: `data/acronyms/defence_procurement_acronyms.json`, sourced from public DAP 2020 glossary/text where indicated in entries. Unknown/ambiguous terms return `UNKNOWN`.
- **Model**: Qwen2.5-1.5B-Instruct GGUF, Q4_K_M, Apache-2.0 licence (upstream model). Local file is required; app gives clear error if missing.
- **OCR**: Not included. Scanned/image PDFs report OCR required.
- **Evaluation**: The included evaluation set is synthetic and small; its measured results do not establish accuracy on real-world documents. The model was not fine-tuned. Test and evaluation datasets should be kept separate.
- **Summaries**: Model output is verified by heuristic checks; unsupported sentences may be removed, but this is not a formal proof of factuality.
