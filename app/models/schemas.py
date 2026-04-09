from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    """Request body for chat endpoint."""

    session_id: str = Field(..., description="Session identifier")
    message: str = Field(..., description="User message")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")


class ChatResponse(BaseModel):
    """Response returned by the chat endpoint."""

    response: str


class HealthResponse(BaseModel):
    status: str
