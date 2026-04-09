# LangGraph + Groq Chat Backend

This project is a minimal, modular chatbot backend built with FastAPI, a
LangGraph-style workflow wrapper, and the Groq LLM API. It uses an in-memory
store for conversation state and is structured so that components can be
replaced with production-ready services (e.g., Redis) later.

Prerequisites
- Python 3.11+ (or latest installed)
- A Groq API key

Setup

1. Create a virtual environment and activate it:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS / Linux
.venv\Scripts\activate     # Windows
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the example env file and set your API key:

```bash
cp .env.example .env
# edit .env and set GROQ_API_KEY
```

Run (development):

```bash
uvicorn app.main:app --reload
```

APIs
- GET /health — simple health check
- POST /chat — body: {"session_id": "user123", "message": "Hello"}

Notes
- The project uses a simple `LangGraphWorkflow` wrapper; replace or extend
  with the real `langgraph` library where appropriate.
- The LLM client assumes an OpenAI-compatible completions endpoint. Adjust
  `GROQ_API_URL` or the payload in `app/services/llm.py` for different
  Groq API shapes (some Groq endpoints may use `/v1/responses`).
