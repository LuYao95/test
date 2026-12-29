from __future__ import annotations

import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeout
from pathlib import Path
from typing import Any, Callable, Dict, List

from orchestrator.errors import AgentTimeout, RuntimeStoreConfigError
from orchestrator.paths import LOGS_DIR

SQLITE_TIMEOUT_SECONDS = 30


class TimeoutScheduler:
    def __init__(self, timeout_seconds: float, path: Path | None = None) -> None:
        self.timeout_seconds = float(timeout_seconds)
        self.path = path
        self.running: Dict[str, Dict[str, Any]] = {}
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS timeout_registrations (
                      workflow_id TEXT NOT NULL,
                      state TEXT NOT NULL,
                      started_at REAL NOT NULL,
                      heartbeat_at REAL NOT NULL,
                      PRIMARY KEY (workflow_id, state)
                    )
                    """
                )
            self._recover()

    def _connect(self) -> sqlite3.Connection:
        if self.path is None:
            raise RuntimeError("timeout store path is not configured")
        last_error = None
        for _ in range(50):
            try:
                conn = sqlite3.connect(self.path, timeout=SQLITE_TIMEOUT_SECONDS)
                conn.execute("PRAGMA busy_timeout = 30000")
                conn.execute("PRAGMA journal_mode = WAL")
                return conn
            except sqlite3.OperationalError as exc:
                last_error = exc
                if "locked" not in str(exc).lower():
                    raise
                time.sleep(0.05)
        raise last_error

    def _recover(self) -> None:
        if self.path is None:
            return
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT workflow_id, state, started_at, heartbeat_at FROM timeout_registrations"
            ).fetchall()
        for workflow_id, state, started_at, heartbeat_at in rows:
            self.running[workflow_id] = {
                "state": state,
                "started_at": float(started_at),
                "heartbeat_at": float(heartbeat_at),
            }

    def enter(self, workflow_id: str, state: str) -> None:
        now = time.time()
        self.running[workflow_id] = {"state": state, "started_at": now, "heartbeat_at": now}
        if self.path is None:
            return
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO timeout_registrations(
                  workflow_id, state, started_at, heartbeat_at
                ) VALUES (?, ?, ?, ?)
                """,
                (workflow_id, state, now, now),
            )

    def heartbeat(self, workflow_id: str) -> None:
        info = self.running.get(workflow_id)
        if info is None:
            return
        now = time.time()
        info["heartbeat_at"] = now
        if self.path is None:
            return
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE timeout_registrations
                SET heartbeat_at = ?
                WHERE workflow_id = ? AND state = ?
                """,
                (now, workflow_id, info["state"]),
            )

    def leave(self, workflow_id: str) -> None:
        info = self.running.pop(workflow_id, None)
        if self.path is None or info is None:
            return
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM timeout_registrations WHERE workflow_id = ? AND state = ?",
                (workflow_id, info["state"]),
            )

    def tick(self) -> List[Dict[str, Any]]:
        if self.path is not None:
            self._recover()
        now = time.time()
        expired = []
        for workflow_id, info in list(self.running.items()):
            marker = float(info.get("heartbeat_at") or info["started_at"])
            elapsed = now - marker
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


def default_timeout_path() -> Path:
    return LOGS_DIR / "timeouts.sqlite"


def create_timeout_scheduler(timeout_seconds: float, path: Path | None = None) -> Any:
    backend = (os.environ.get("MAS_RUNTIME_STORE") or "sqlite").strip().lower() or "sqlite"
    if path is not None or backend == "sqlite":
        return TimeoutScheduler(timeout_seconds, path=path)
    if backend == "redis":
        from orchestrator.redis_store import RedisTimeoutScheduler

        return RedisTimeoutScheduler(timeout_seconds)
    raise RuntimeStoreConfigError(f"unsupported MAS_RUNTIME_STORE: {backend}")
