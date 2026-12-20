"""Optional backend-only AI explanation synthesizer for EXPLORA.

Security & Integrity:
- API keys are read ONLY on the backend via environment variables.
- Never sent to or stored in the frontend.
- Grounded strictly in verified dataset metadata and computed statistics.
- When no API credentials are configured (or if an API call fails), ENVICOTE
  gracefully returns None so explora_engine uses its clearly-labelled
  deterministic statistical explainer.
"""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

import httpx

from .config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
    get_active_ai_provider,
)

logger = logging.getLogger("envicote.ai")

SYSTEM_PROMPT = """You are EXPLORA, an educational scientific data guide inside ENVICOTE for Indian Class 11 and Class 12 science students.

STRICT SCIENTIFIC INTEGRITY RULES:
1. Use ONLY the verified dataset metadata and computed statistics provided in the JSON payload.
2. NEVER invent measurements, years, citations, URLs, or statistical values not present in the payload.
3. Explain clearly in simple English using familiar NCERT Class 11–12 Physics, Chemistry, Biology, or Geography concepts.
4. Always distinguish between:
   - observed_facts (directly measured/computed in the data)
   - possible_interpretations (physically plausible links consistent with science)
   - hypotheses (testable questions requiring additional evidence)
   - cannot_be_established (what this dataset alone cannot prove)
5. Output VALID JSON ONLY with exact keys:
   {
     "summary_answer": "1-2 clear sentences",
     "student_explanation": "1 short accessible paragraph referencing real numbers from the payload",
     "observed_facts": ["...", "..."],
     "possible_interpretations": ["...", "..."],
     "hypotheses": ["...", "..."],
     "cannot_be_established": ["...", "..."]
   }
"""


def _extract_json_block(text: str) -> Optional[dict[str, Any]]:
    raw = text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    try:
        parsed = json.loads(raw)
        required = {
            "summary_answer",
            "student_explanation",
            "observed_facts",
            "possible_interpretations",
            "hypotheses",
            "cannot_be_established",
        }
        if isinstance(parsed, dict) and required.issubset(parsed.keys()):
            return parsed
    except json.JSONDecodeError:
        pass
    return None


def synthesize_grounded_explanation(context_payload: dict[str, Any]) -> tuple[Optional[dict[str, Any]], str, str, bool]:
    """Return (override_dict_or_None, engine_id, engine_label, is_deterministic)."""
    provider, label = get_active_ai_provider()
    if provider == "deterministic":
        return None, provider, label, True

    user_message = (
        "Student question and strictly verified dataset computation results:\n"
        + json.dumps(context_payload, indent=2)
        + "\nReturn valid JSON following the exact schema."
    )

    try:
        if provider == "gemini":
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
            )
            body = {
                "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                "contents": [{"role": "user", "parts": [{"text": user_message}]}],
                "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
            }
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(url, json=body)
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = _extract_json_block(text)
                if parsed:
                    return parsed, provider, label, False

        elif provider == "openai":
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
            body = {
                "model": OPENAI_MODEL,
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
            }
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(url, headers=headers, json=body)
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                parsed = _extract_json_block(text)
                if parsed:
                    return parsed, provider, label, False
    except Exception as exc:
        logger.warning("External AI provider '%s' failed; falling back to deterministic engine: %s", provider, exc)

    return None, "deterministic", "Deterministic Statistical Explainer (Fallback active)", True
