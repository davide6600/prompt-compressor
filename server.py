"""
Prompt Compressor — Local FastAPI server.

Uses LLMLingua-2 (BERT-base multilingual, ~500MB) to compress prompts before
pasting them into AI coding agents (Copilot, Antigravity, Cursor, etc.).

Model is downloaded once to Prompt-Compressor/models/ and reused on every
subsequent startup — no internet needed after first run.

Run with: uvicorn server:app --reload --port 8000
"""

import os
import time
import logging
from pathlib import Path
from typing import Optional

# Redirect HuggingFace cache to our local models/ folder BEFORE importing
# any transformers/llmlingua code so the env var is picked up correctly.
MODELS_DIR = Path(__file__).parent / "models"
MODELS_DIR.mkdir(exist_ok=True)
os.environ["HF_HOME"] = str(MODELS_DIR)

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("prompt-compressor")

app = FastAPI(title="Prompt Compressor", version="1.0.0")

# ─── Lazy-load LLMLingua-2 singleton ───────────────────────────
_compressor = None

def get_compressor():
    """
    Lazy-load the LLMLingua-2 compressor on first use.
    WHY lazy: the model download (~500MB) + load takes 10-15s.
    We don't want to block server startup — only pay this cost
    when the user actually submits their first compression.
    """
    global _compressor
    if _compressor is not None:
        return _compressor

    from llmlingua import PromptCompressor
    logger.info(f"Loading LLMLingua-2 model... (cache: {MODELS_DIR})")
    start = time.time()
    # WHY bert-base and NOT xlm-roberta-large:
    #   - bert-base: ~500MB, fast enough for CPU, good quality
    #   - xlm-roberta-large: 2.24GB, overkill for document compression
    _compressor = PromptCompressor(
        model_name="microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank",
        use_llmlingua2=True,
        device_map="cpu",
    )
    logger.info(f"Model loaded in {time.time() - start:.1f}s")
    return _compressor


# ─── API Endpoints ─────────────────────────────────────────────

@app.post("/api/compress")
async def compress_prompt(request: Request):
    """
    Compress a prompt via LLMLingua-2.

    Body JSON:
        text (str): The prompt/code/log to compress
        rate (float): Compression ratio — 0.3 = keep 30%, 0.5 = keep 50% (default 0.5)
        instruction (str, optional): High-level instruction to preserve during compression
    """
    body = await request.json()
    text = body.get("text", "").strip()
    rate = body.get("rate", 0.5)
    instruction = body.get("instruction", "")

    if not text:
        return JSONResponse({"error": "No text provided"}, status_code=400)

    # Clamp rate to sane bounds
    rate = max(0.1, min(0.9, rate))

    try:
        compressor = get_compressor()
        start = time.time()

        # force_tokens: characters that must survive compression
        # to preserve code structure, JSON braces, and markdown
        result = compressor.compress_prompt(
            context=[text],
            instruction=instruction,
            rate=rate,
            force_tokens=[
                "\n", "{", "}", "[", "]", "```",
                "def ", "class ", "import ", "from ",
                "//", "#", ":", "=", "return"
            ],
        )

        elapsed = time.time() - start
        compressed_text = result.get("compressed_prompt", text)
        
        # Prepend information header for the AI agent
        keep_percent = int(rate * 100)
        header = f"> [CONTESTO COMPRESSO tramite LLMLingua-2 - Mantieni {keep_percent}% dei token originali]\n\n"
        compressed = header + compressed_text

        origin_tokens = result.get("origin_tokens", 0)
        compressed_tokens = result.get("compressed_tokens", 0)

        return {
            "compressed": compressed,
            "origin_tokens": origin_tokens,
            "compressed_tokens": compressed_tokens,
            "saved_tokens": origin_tokens - compressed_tokens,
            "ratio": round(compressed_tokens / max(origin_tokens, 1), 3),
            "elapsed_ms": round(elapsed * 1000),
        }
    except Exception as e:
        logger.exception("Compression failed")
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/health")
async def health():
    """Quick health check — does NOT load the model."""
    return {"status": "ok", "model_loaded": _compressor is not None}


# ─── Serve the frontend HTML ──────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the single-page UI from index.html."""
    html_path = Path(__file__).parent / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))
