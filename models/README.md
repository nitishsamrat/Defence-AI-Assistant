# Model weights

Do not put GGUF files in this folder if the project lives inside OneDrive.

The app reads the model from the directory in `MODEL_DIR` (see `.env`).
On this machine the intended path is:

`C:\Users\nitis\defence-ai-models\qwen2.5-1.5b-instruct-q4_k_m.gguf`

Download it once with:

```powershell
.\.venv\Scripts\python scripts\download_model.py
```

The file is about 1.1 GB. After that download, summarisation does not need the internet.
The running app never calls a cloud model API.
