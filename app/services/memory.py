"""Simple in-memory session memory store.

This provides a thin interface for storing per-session message history.
It is intentionally simple so it can be swapped later for Redis or another
backend.
"""

from typing import Dict, List


class InMemoryMemory:
    """In-memory storage for chat history keyed by session_id."""

    def __init__(self) -> None:
        self.store: Dict[str, List[Dict[str, str]]] = {}

    def get(self, session_id: str) -> List[Dict[str, str]]:
        """Return the chat history for a session (list of role/content dicts)."""

        return self.store.get(session_id, [])

    def append(self, session_id: str, role: str, content: str) -> None:
        """Append a message to the session history."""

        self.store.setdefault(session_id, []).append({"role": role, "content": content})

    def clear(self, session_id: str) -> None:
        """Clear the session history."""

        self.store.pop(session_id, None)
