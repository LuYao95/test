from __future__ import annotations

from pathlib import Path

from orchestrator.idempotency import IdempotencyStore


def test_idempotency_survives_new_store_instance(tmp_path: Path) -> None:
    path = tmp_path / "idempotency.sqlite"
    first = IdempotencyStore(path)
    first.mark("msg-persist-1")
    assert first.seen("msg-persist-1") is True

    second = IdempotencyStore(path)
    assert second.seen("msg-persist-1") is True
    assert second.seen("msg-missing") is False
