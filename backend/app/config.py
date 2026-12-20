"""Configuration for the ENVICOTE FastAPI backend."""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

DATASETS_DIR = BASE_DIR / "datasets"
RAW_DIR = DATASETS_DIR / "raw"
PROCESSED_DIR = DATASETS_DIR / "processed"
MANIFEST_PATH = DATASETS_DIR / "manifest.json"

AI_PROVIDER = os.getenv("ENVICOTE_AI_PROVIDER", "none").strip().lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ENVICOTE_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    ).split(",")
    if origin.strip()
]

HOST = os.getenv("ENVICOTE_HOST", "127.0.0.1")
PORT = int(os.getenv("ENVICOTE_PORT", "8000"))


def get_active_ai_provider() -> tuple[str, str]:
    """Return (provider_id, label). Keys are never exposed."""
    if AI_PROVIDER == "gemini" and GEMINI_API_KEY:
        return ("gemini", f"Google Gemini ({GEMINI_MODEL})")
    if AI_PROVIDER == "openai" and OPENAI_API_KEY:
        return ("openai", f"OpenAI ({OPENAI_MODEL})")
    # Auto-detect if user provided a key without changing ENVICOTE_AI_PROVIDER
    if AI_PROVIDER == "auto":
        if GEMINI_API_KEY:
            return ("gemini", f"Google Gemini ({GEMINI_MODEL})")
        if OPENAI_API_KEY:
            return ("openai", f"OpenAI ({OPENAI_MODEL})")
    return ("deterministic", "Deterministic Statistical Explainer (No External LLM Key)")
