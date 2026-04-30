"""Event Bus - pub/sub event system."""

from __future__ import annotations

from typing import Dict, List, Callable, Any
from datetime import datetime


class EventBus:
    """
    Simple event bus for inter-module communication.
    """

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._event_log: List[Dict[str, Any]] = []

    def on(self, event: str, handler: Callable) -> None:
        """Register an event handler."""
        if event not in self._handlers:
            self._handlers[event] = []
        self._handlers[event].append(handler)

    def emit(self, event: str, data: Any = None) -> None:
        """Emit an event to all registered handlers."""
        entry = {"event": event, "data": data, "timestamp": datetime.now().isoformat()}
        self._event_log.append(entry)

        for handler in self._handlers.get(event, []):
            try:
                handler(data)
            except Exception as e:
                print(f"[EventBus] Handler error for {event}: {e}")

    def get_log(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent events."""
        return self._event_log[-limit:]
