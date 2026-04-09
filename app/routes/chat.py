"""Chat routes using FastAPI."""

from fastapi import APIRouter, HTTPException
from ..models.schemas import ChatRequest, ChatResponse, HealthResponse
from ..services.memory import InMemoryMemory
from ..services.graph import LangGraphWorkflow
import logging

router = APIRouter()

# Simple singletons for now; these can be replaced with DI later.
memory = InMemoryMemory()
workflow = LangGraphWorkflow(memory)


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Basic health check."""

    return HealthResponse(status="ok")


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Handle a chat message for a given session.

    The endpoint requires a `session_id` and `message` field. The server
    maintains a simple in-memory conversation state per session.
    """

    try:
        response_text = await workflow.run(request.session_id, request.message, stream=request.stream)
        return ChatResponse(response=response_text)
    except Exception as exc:  # pragma: no cover - bubble up for now
        logging.exception("Error during chat")
        raise HTTPException(status_code=500, detail=str(exc))
