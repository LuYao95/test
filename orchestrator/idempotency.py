from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from typing import Any

from orchestrator.errors import RuntimeStoreConfigError
from orchestrator.paths import LOGS_DIR

LEGACY_WORKFLOW_ID = "legacy"
SQLITE_TIMEOUT_SECONDS = 30


class IdempotencyStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (LOGS_DIR / "idempotency.sqlite")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            self._ensure_schema(conn)

    def _connect(self) -> sqlite3.Connection:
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
        self._migrate_legacy_schema(conn)

    def _migrate_legacy_schema(self, conn: sqlite3.Connection) -> None:
        try:
            conn.execute(
                """
                CREATE TABLE seen_messages_migrating (
                  workflow_id TEXT NOT NULL,
                  message_id TEXT NOT NULL,
                  seen_at TEXT DEFAULT CURRENT_TIMESTAMP,
                  PRIMARY KEY (workflow_id, message_id)
                )
                """
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO seen_messages_migrating(workflow_id, message_id, seen_at)
                SELECT ?, message_id, seen_at FROM seen_messages
                """,
                (LEGACY_WORKFLOW_ID,),
            )
            self._after_legacy_copy(conn)
            conn.execute("DROP TABLE seen_messages")
            conn.execute("ALTER TABLE seen_messages_migrating RENAME TO seen_messages")
        except Exception:
            tables = {
                item[0]
                for item in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            }
            if "seen_messages" in tables and "seen_messages_migrating" in tables:
                conn.execute("DROP TABLE seen_messages_migrating")
            elif "seen_messages" not in tables and "seen_messages_migrating" in tables:
                conn.execute("ALTER TABLE seen_messages_migrating RENAME TO seen_messages")
            conn.commit()
            raise

    def _after_legacy_copy(self, conn: sqlite3.Connection) -> None:
        return None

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


def create_idempotency_store(path: Path | None = None) -> Any:
    backend = (os.environ.get("MAS_RUNTIME_STORE") or "sqlite").strip().lower() or "sqlite"
    if path is not None or backend == "sqlite":
        return IdempotencyStore(path)
    if backend == "redis":
        from orchestrator.redis_store import RedisIdempotencyStore

        return RedisIdempotencyStore()
    raise RuntimeStoreConfigError(f"unsupported MAS_RUNTIME_STORE: {backend}")
