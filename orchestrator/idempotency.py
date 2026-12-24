from __future__ import annotations

import sqlite3
from pathlib import Path

from orchestrator.paths import LOGS_DIR

LEGACY_WORKFLOW_ID = "legacy"


class IdempotencyStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (LOGS_DIR / "idempotency.sqlite")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            self._ensure_schema(conn)

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _ensure_schema(self, conn: sqlite3.Connection) -> None:
        row = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'seen_messages'"
        ).fetchone()
        if row is None:
            self._create_table(conn)
            return
        columns = {
            item[1]
            for item in conn.execute("PRAGMA table_info(seen_messages)").fetchall()
        }
        if "workflow_id" in columns:
            return
        conn.execute("ALTER TABLE seen_messages RENAME TO seen_messages_legacy")
        self._create_table(conn)
        conn.execute(
            """
            INSERT OR IGNORE INTO seen_messages(workflow_id, message_id, seen_at)
            SELECT ?, message_id, seen_at FROM seen_messages_legacy
            """,
            (LEGACY_WORKFLOW_ID,),
        )
        conn.execute("DROP TABLE seen_messages_legacy")

    def _create_table(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS seen_messages (
              workflow_id TEXT NOT NULL,
              message_id TEXT NOT NULL,
              seen_at TEXT DEFAULT CURRENT_TIMESTAMP,
              PRIMARY KEY (workflow_id, message_id)
            )
            """
        )

    def seen(self, workflow_id: str, message_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT 1 FROM seen_messages
                WHERE workflow_id = ? AND message_id = ?
                """,
                (workflow_id, message_id),
            ).fetchone()
        return row is not None

    def mark(self, workflow_id: str, message_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO seen_messages(workflow_id, message_id)
                VALUES (?, ?)
                """,
                (workflow_id, message_id),
            )
