"""Groq LLM integration utilities.

This module contains a simple async wrapper around the Groq-compatible
HTTP API. It uses `httpx` and reads configuration from `app.core.config`.
"""

from typing import Optional
import httpx
from ..core.config import settings


async def call_groq(prompt: str, model: Optional[str] = None, stream: bool = False) -> str:
    """Call the Groq API to generate a completion for the given prompt.

    Args:
        prompt: The text prompt to send to the model.
        model: Optional model name; falls back to configured default.
        stream: Streaming not implemented in this simple wrapper (placeholder).

    Returns:
        The model's text output.
    """

    model = model or settings.MODEL_NAME
    base = settings.GROQ_API_URL.rstrip("/")
    # Default to an OpenAI-compatible completions endpoint; make this configurable.
    url = f"{base}/v1/completions"
    headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "prompt": prompt,
        "max_tokens": 512,
        "temperature": 0.2,
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        # Fallback for local development when the Groq API is unreachable or
        # no valid API key is present. Return a simple echoed response so the
        # chat flow can be tested end-to-end without external LLM access.
        return f"(local-fallback) I received: {prompt[:200]}"

    # Try several common response shapes for compatibility.
    if isinstance(data, dict):
        if "choices" in data and len(data["choices"]) > 0:
            first = data["choices"][0]
            # OpenAI-style: {choices:[{text: "..."}]}
            text = first.get("text") or first.get("message", {}).get("content")
            if text:
                return text
        # Some APIs return {text: "..."}
        if "text" in data:
            return data["text"]

    # Fallback: return stringified JSON
    return str(data)
