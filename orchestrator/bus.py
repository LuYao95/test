from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable


class InMemoryBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[dict[str, Any]], None]]] = defaultdict(list)
        self.history: list[dict[str, Any]] = []

    def subscribe(self, event_type: str, handler: Callable[[dict[str, Any]], None]) -> None:
        self._subscribers[event_type].append(handler)

    def publish(self, envelope: dict[str, Any]) -> None:
        self.history.append(envelope)
        for handler in self._subscribers.get(envelope["event_type"], []):
            handler(envelope)
        for handler in self._subscribers.get("*", []):
            handler(envelope)
