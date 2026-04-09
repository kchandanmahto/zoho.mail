"""LangGraph workflow wrapper.

This module defines a small workflow abstraction that follows the requested
structure: input node, LLM processing node, optional tool node, and output
node. It uses the LLM service and the memory store.

Note: a minimal "LangGraph"-style class is provided so the project remains
modular and ready to integrate the real `langgraph` library later.
"""

from typing import Any
from ..services.llm import call_groq
from ..services.memory import InMemoryMemory
from ..core.config import settings


class LangGraphWorkflow:
    """Simple workflow to orchestrate a chat turn.

    The class is intentionally small and synchronous in structure so it's easy
    to replace the internals with a true `langgraph` workflow later.
    """

    def __init__(self, memory: InMemoryMemory) -> None:
        self.memory = memory

    async def run(self, session_id: str, message: str, stream: bool = False) -> str:
        """Run the workflow for a single user message.

        Steps:
        - Input node: append user message to memory
        - (Optional) Tool node: placeholder for tool execution
        - LLM node: build prompt and call Groq LLM
        - Output node: store and return assistant response
        """

        # Input node
        self.memory.append(session_id, "user", message)

        # Build prompt from memory
        history = self.memory.get(session_id)
        prompt = self._build_prompt(history)

        # (Optional) Tool node would go here

        # LLM processing node
        response_text = await call_groq(prompt, model=settings.MODEL_NAME, stream=stream)

        # Output node: save assistant message
        self.memory.append(session_id, "assistant", response_text)

        return response_text

    def _build_prompt(self, history: Any) -> str:
        """Create a simple text prompt from the session history.

        This is a minimal prompt templating system; replace with a richer
        template engine if desired.
        """

        lines = []
        for m in history:
            role = m.get("role")
            content = m.get("content")
            lines.append(f"{role}: {content}")
        lines.append("assistant:")
        return "\n".join(lines)
