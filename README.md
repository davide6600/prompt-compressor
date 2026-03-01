# ⚡ Prompt Compressor

**Compress your prompts locally before sending them to AI agents — no data leaves your machine.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runs Locally](https://img.shields.io/badge/Runs-100%25%20Locally-brightgreen)](https://github.com/davide6600/prompt-compressor)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-009688?logo=fastapi)](https://fastapi.tiangolo.com/)

---

## 🧠 What Is This?

AI coding agents like GitHub Copilot, Google Antigravity, and Cursor charge tokens for every word in your prompt. Long logs, big files, and verbose documentation waste tokens — and often hit context limits.

**Prompt Compressor** removes filler words and low-value sentences from your text using **[LLMLingua-2](https://github.com/microsoft/LLMLingua)** (Microsoft Research), a BERT-based model trained specifically for prompt compression. It keeps the meaning intact while dramatically reducing token count.

### How it works

```
Your long text
      │
      ▼
LLMLingua-2 (runs locally on CPU)
      │  removes low-information tokens
      ▼
Compressed text (30–70% fewer tokens)
      │
      ▼
Paste into Copilot / Antigravity / Cursor / ChatGPT
```

**The model runs 100% on your machine. Nothing is sent to any server.**

---

## ✨ Features

- 🔒 **Fully local** — no API key, no internet needed after first run
- ⚡ **Fast** — compression takes 1–5 seconds after model load
- 🎚️ **Adjustable compression** — keep 10% to 90% of original tokens
- 📌 **Instruction-guided** — tell the model what to preserve (e.g. "keep the bug details")
- 📋 **One-click copy** — result is ready to paste instantly
- 🖥️ **Simple UI** — browser-based, no install of frontend tools required

---

## 🖥️ System Requirements

| Requirement | Minimum |
|---|---|
| Python | 3.9 or higher |
| RAM | 2 GB free (4 GB recommended) |
| Disk | ~1 GB (for the model cache) |
| OS | Windows, macOS, Linux |
| Internet | Only on first run (model download ~500 MB) |

---

## 🚀 Quick Start

### Option A — Windows (double-click)

1. Download or clone this repository
2. Double-click **`start.bat`**
3. On first run it will:
   - Create a Python virtual environment
   - Install all dependencies
   - Download the LLMLingua-2 model (~500 MB, one-time only)
4. Your browser opens automatically at `http://localhost:8000`

### Option B — Manual (Windows / macOS / Linux)

```bash
# 1. Clone the repository
git clone https://github.com/davide6600/prompt-compressor.git
cd prompt-compressor

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
uvicorn server:app --host 127.0.0.1 --port 8000

# 5. Open your browser at http://localhost:8000
```

---

## 📖 How to Use

1. **Paste** your prompt, code snippet, log file, or documentation into the left text area
2. **Set the compression level** with the slider — e.g. "Keep 30%" = aggressive compression, "Keep 70%" = light compression
3. *(Optional)* **Type an instruction** in the box below the slider to guide the model — for example:
   - `"Fix the bug in this function"`
   - `"Summarize the error and its context"`
   - `"Keep all class names and method signatures"`
4. Click **Compress** (or press `Ctrl+Enter`)
5. Review the compressed text on the right
6. Click **Copy** and paste it into your AI agent

### Compression Level Guide

| Slider | Tokens Kept | Best For |
|---|---|---|
| Keep 70–90% | Very light | Removing obvious filler, conversational text |
| Keep 40–60% | Moderate | Logs, documentation, meeting notes |
| Keep 20–35% | Aggressive | Large context dumps, long error traces |
| Keep 10–15% | Maximum | Only when you need extreme token reduction |

> **Tip:** Always review the compressed output before pasting. The model is good but not perfect — especially with highly structured code. Use the instruction field to protect critical parts.

---

## ⚙️ How the Model Works

This tool uses **LLMLingua-2** with the `microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank` checkpoint:

- It is a **token classification model**: for each token in your text, it predicts whether to keep or discard it.
- It supports **multilingual input** (English, Italian, Spanish, French, German, and more).
- It runs on **CPU** — no GPU required.
- The model is cached locally in the `models/` folder after the first download.

Certain tokens are always preserved regardless of the compression rate:

```
newlines, {, }, [, ], ```, def, class, import, from, //, #, :, =, return
```

This ensures code structure and markdown formatting survive compression.

---

## 📁 Project Structure

```
prompt-compressor/
├── server.py          # FastAPI backend — compression API + static file serving
├── index.html         # Single-page frontend UI (no build step needed)
├── requirements.txt   # Python dependencies
├── start.bat          # Windows one-click launcher
├── favicon.ico        # Browser tab icon
├── favicon-32x32.png  # Browser tab icon (32px)
├── .gitignore         # Excludes venv/, models/, __pycache__
├── LICENSE            # MIT License
└── README.md          # This file

# Generated at runtime (not committed):
# models/              ← LLMLingua-2 model cache (~500 MB)
# venv/                ← Python virtual environment
```

---

## 🔌 API Reference

The server exposes a simple REST API if you want to integrate it into scripts or other tools.

### `POST /api/compress`

Compress a text prompt.

**Request body (JSON):**

```json
{
  "text": "Your long prompt here...",
  "rate": 0.5,
  "instruction": "Keep the error details"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `text` | string | ✅ | The text to compress |
| `rate` | float | ❌ | Fraction of tokens to keep (default: `0.5`) |
| `instruction` | string | ❌ | Hint for what to preserve |

**Response (JSON):**

```json
{
  "compressed": "> [CONTESTO COMPRESSO tramite LLMLingua-2 - Mantieni 50% dei token originali]\n\n...",
  "origin_tokens": 1200,
  "compressed_tokens": 604,
  "saved_tokens": 596,
  "ratio": 0.503,
  "elapsed_ms": 1847
}
```

### `GET /api/health`

Quick health check. Does **not** load the model.

```json
{ "status": "ok", "model_loaded": false }
```

---

## 🛠️ Troubleshooting

### ❌ `python` is not recognized

Make sure Python 3.9+ is installed and added to your PATH.  
Download from: https://www.python.org/downloads/

### ❌ First compression is very slow

The first time you compress, the model (~500 MB) must be downloaded from HuggingFace. This can take 2–10 minutes depending on your connection. Subsequent runs are instant because the model is cached in `models/`.

### ❌ `ModuleNotFoundError: No module named 'llmlingua'`

The virtual environment is not active. Run:
```bash
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```
Then run `pip install -r requirements.txt` again.

### ❌ Port 8000 already in use

Another process is using port 8000. Use a different port:
```bash
uvicorn server:app --host 127.0.0.1 --port 8001
```
Then open `http://localhost:8001` in your browser.

### ❌ Out of memory error

Try closing other applications. The model requires ~1.5 GB of RAM. If you have less than 4 GB free, you may encounter issues.

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Backend | [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) |
| Compression | [LLMLingua-2](https://github.com/microsoft/LLMLingua) (Microsoft Research) |
| Model | `bert-base-multilingual-cased` fine-tuned on MeetingBank |
| Frontend | Single-page HTML + Vanilla CSS + Vanilla JS (no build step) |
| Runtime | Python 3.9+, CPU only |

---

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or pull requests for:
- Bug fixes
- New features (e.g. file upload, batch compression)
- UI improvements
- macOS/Linux launcher scripts

---

## 📄 License

This project is released under the [MIT License](LICENSE).

The LLMLingua-2 model is developed by Microsoft Research and distributed under its own license. See [microsoft/LLMLingua](https://github.com/microsoft/LLMLingua) for details.
