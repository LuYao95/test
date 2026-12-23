from __future__ import annotations

import sqlite3
from pathlib import Path

from orchestrator.paths import LOGS_DIR


class IdempotencyStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (LOGS_DIR / "idempotency.sqlite")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS seen_messages (message_id TEXT PRIMARY KEY, seen_at TEXT DEFAULT CURRENT_TIMESTAMP)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def seen(self, message_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM seen_messages WHERE message_id = ?",
                (message_id,),
            ).fetchone()
        return row is not None

    def mark(self, message_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO seen_messages(message_id) VALUES (?)",
                (message_id,),
            )
