from __future__ import annotations

import sqlite3
from pathlib import Path

from orchestrator.idempotency import LEGACY_WORKFLOW_ID, IdempotencyStore


def test_idempotency_survives_new_store_instance(tmp_path: Path) -> None:
    path = tmp_path / "idempotency.sqlite"
    first = IdempotencyStore(path)
    first.mark("wf-persist", "msg-persist-1")
    assert first.seen("wf-persist", "msg-persist-1") is True

    second = IdempotencyStore(path)
    assert second.seen("wf-persist", "msg-persist-1") is True
    assert second.seen("wf-persist", "msg-missing") is False
    assert second.seen("wf-other", "msg-persist-1") is False


def test_same_message_id_is_isolated_across_workflows(tmp_path: Path) -> None:
    store = IdempotencyStore(tmp_path / "idempotency.sqlite")
    store.mark("wf-a", "msg-shared")
    assert store.seen("wf-a", "msg-shared") is True
    assert store.seen("wf-b", "msg-shared") is False
    store.mark("wf-b", "msg-shared")
    assert store.seen("wf-b", "msg-shared") is True


def test_legacy_message_id_schema_migrates_without_blocking_new_workflow(tmp_path: Path) -> None:
    path = tmp_path / "idempotency.sqlite"
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE seen_messages (message_id TEXT PRIMARY KEY, seen_at TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        conn.execute("INSERT INTO seen_messages(message_id) VALUES (?)", ("msg-legacy-1",))

    store = IdempotencyStore(path)
    assert store.seen(LEGACY_WORKFLOW_ID, "msg-legacy-1") is True
    assert store.seen("wf-new", "msg-legacy-1") is False

    reopened = IdempotencyStore(path)
    assert reopened.seen(LEGACY_WORKFLOW_ID, "msg-legacy-1") is True
    assert reopened.seen("wf-new", "msg-legacy-1") is False
    reopened.mark("wf-new", "msg-legacy-1")
    assert reopened.seen("wf-new", "msg-legacy-1") is True


def test_legacy_migration_rolls_back_when_copy_fails(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "idempotency.sqlite"
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE seen_messages (message_id TEXT PRIMARY KEY, seen_at TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        conn.execute("INSERT INTO seen_messages(message_id) VALUES (?)", ("msg-legacy-fail",))

    def boom(self, conn) -> None:
        raise RuntimeError("forced migration failure")

    monkeypatch.setattr(IdempotencyStore, "_after_legacy_copy", boom)
    try:
        IdempotencyStore(path)
        raise AssertionError("expected migration failure")
    except RuntimeError as exc:
        assert "forced migration failure" in str(exc)

    with sqlite3.connect(path) as conn:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        }
        columns = {row[1] for row in conn.execute("PRAGMA table_info(seen_messages)").fetchall()}
        row = conn.execute(
            "SELECT message_id FROM seen_messages WHERE message_id = ?",
            ("msg-legacy-fail",),
        ).fetchone()
    assert "seen_messages" in tables
    assert "seen_messages_migrating" not in tables
    assert "workflow_id" not in columns
    assert row is not None

    monkeypatch.undo()
    recovered = IdempotencyStore(path)
    assert recovered.seen(LEGACY_WORKFLOW_ID, "msg-legacy-fail") is True
    assert recovered.seen("wf-new", "msg-legacy-fail") is False
