from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeout
from typing import Any, Callable, Dict, List

from orchestrator.errors import AgentTimeout


class TimeoutScheduler:
    def __init__(self, timeout_seconds: float) -> None:
        self.timeout_seconds = float(timeout_seconds)
        self.running: Dict[str, Dict[str, Any]] = {}

    def enter(self, workflow_id: str, state: str) -> None:
        self.running[workflow_id] = {"state": state, "started_at": time.time()}

    def leave(self, workflow_id: str) -> None:
        self.running.pop(workflow_id, None)

    def tick(self) -> List[Dict[str, Any]]:
        now = time.time()
        expired = []
        for workflow_id, info in list(self.running.items()):
            elapsed = now - float(info["started_at"])
            if elapsed >= self.timeout_seconds:
                expired.append(
                    {
                        "workflow_id": workflow_id,
                        "state": info["state"],
                        "elapsed_seconds": elapsed,
                    }
                )
        return expired

    def call(self, role: str, fn: Callable[[], Any], retries: int = 1) -> Any:
        attempts = retries + 1
        last_timeout = None
        for attempt in range(attempts):
            try:
                return self._call_once(fn)
            except AgentTimeout as exc:
                last_timeout = exc
                if attempt + 1 >= attempts:
                    break
        raise AgentTimeout(role, self.timeout_seconds, attempts) from last_timeout

    def _call_once(self, fn: Callable[[], Any]) -> Any:
        if self.timeout_seconds <= 0:
            return fn()
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(fn)
            try:
                return future.result(timeout=self.timeout_seconds)
            except FuturesTimeout as exc:
                raise AgentTimeout("agent", self.timeout_seconds, 1) from exc
