"""Minimal single-file FastAPI app with Groq LLM wrapper and in-memory memory.

This file is intentionally self-contained to make it easy to run and test.
It provides the `/health` and `/chat` endpoints and a simple fallback LLM
response for local development when the Groq API is not reachable.
"""

import os
import logging
from typing import Dict, List

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Configuration via environment
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = os.getenv("GROQ_API_URL", "https://api.groq.ai")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3")

app = FastAPI(title="Minimal Groq Chat Backend")

logging.basicConfig(level=logging.INFO)

# Simple in-memory conversation store: {session_id: [{role, content}, ...]}
memory: Dict[str, List[Dict[str, str]]] = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
async def health() -> Dict[str, str]:
    """Basic health check."""

    return {"status": "ok"}


def append_memory(session_id: str, role: str, content: str) -> None:
    memory.setdefault(session_id, []).append({"role": role, "content": content})


def build_prompt(history: List[Dict[str, str]]) -> str:
    parts = [f"{m['role']}: {m['content']}" for m in history]
    parts.append("assistant:")
    return "\n".join(parts)


async def call_groq(prompt: str) -> str:
    """Call a Groq/OpenAI-compatible completions endpoint. Return text or
    a local fallback if the API call fails (useful for local testing).
    """

    url = f"{GROQ_API_URL.rstrip('/')}/v1/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"} if GROQ_API_KEY else {}
    payload = {"model": MODEL_NAME, "prompt": prompt, "max_tokens": 512, "temperature": 0.2}

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        if isinstance(data, dict):
            # OpenAI-style
            if "choices" in data and len(data["choices"]) > 0:
                first = data["choices"][0]
                text = first.get("text") or first.get("message", {}).get("content")
                if text:
                    return text
            if "text" in data:
                return data["text"]

        return str(data)
    except Exception:
        logging.exception("Groq call failed; using local fallback")
        return f"(local-fallback) I received: {prompt[:200]}"


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    """Handle a chat turn for a given session.

    Stores conversation state in-memory and returns assistant text.
    """

    append_memory(req.session_id, "user", req.message)
    prompt = build_prompt(memory.get(req.session_id, []))
    try:
        resp_text = await call_groq(prompt)
    except Exception as exc:
        logging.exception("Error calling LLM")
        raise HTTPException(status_code=500, detail=str(exc))

    append_memory(req.session_id, "assistant", resp_text)
    return ChatResponse(response=resp_text)

