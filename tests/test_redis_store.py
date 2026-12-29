from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

from orchestrator.errors import RuntimeStoreConfigError, RuntimeStoreError
from orchestrator.idempotency import IdempotencyStore, create_idempotency_store
from orchestrator.redis_store import FakeRedisClient, RedisIdempotencyStore, RedisTimeoutScheduler
from orchestrator.runtime import Runtime
from orchestrator.timeout import TimeoutScheduler, create_timeout_scheduler


def test_default_factory_uses_sqlite(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MAS_RUNTIME_STORE", raising=False)
    store = create_idempotency_store(tmp_path / "idempotency.sqlite")
    scheduler = create_timeout_scheduler(30, path=tmp_path / "timeouts.sqlite")
    assert isinstance(store, IdempotencyStore)
    assert isinstance(scheduler, TimeoutScheduler)
    store.mark("wf-local", "msg-local")
    assert store.seen("wf-local", "msg-local") is True


def test_explicit_sqlite_path_keeps_sqlite_even_if_redis_requested(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MAS_RUNTIME_STORE", "redis")
    store = create_idempotency_store(tmp_path / "idempotency.sqlite")
    scheduler = create_timeout_scheduler(30, path=tmp_path / "timeouts.sqlite")
    assert isinstance(store, IdempotencyStore)
    assert isinstance(scheduler, TimeoutScheduler)


def test_runtime_explicit_sqlite_paths_are_not_polluted_by_redis_switch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MAS_RUNTIME_STORE", "redis")
    runtime = Runtime(
        mock=True,
        artifacts_root=tmp_path / "artifacts",
        audit_path=tmp_path / "audit.jsonl",
        idempotency_path=tmp_path / "idempotency.sqlite",
    )
    assert isinstance(runtime.idempotency, IdempotencyStore)
    assert isinstance(runtime.timeout, TimeoutScheduler)


def test_redis_store_requires_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAS_RUNTIME_STORE", "redis")
    monkeypatch.delenv("MAS_REDIS_URL", raising=False)
    with pytest.raises(RuntimeStoreConfigError, match="MAS_REDIS_URL"):
        create_idempotency_store()
    with pytest.raises(RuntimeStoreConfigError, match="MAS_REDIS_URL"):
        create_timeout_scheduler(30)


def test_redis_fake_idempotency_is_isolated_across_workflows() -> None:
    store = RedisIdempotencyStore(client=FakeRedisClient())
    store.mark("wf-a", "msg-shared")
    assert store.seen("wf-a", "msg-shared") is True
    assert store.seen("wf-b", "msg-shared") is False
    store.mark("wf-a", "msg-shared")
    assert store.seen("wf-a", "msg-shared") is True
    store.mark("wf-b", "msg-shared")
    assert store.seen("wf-b", "msg-shared") is True


def test_redis_fake_timeout_enter_heartbeat_leave_and_recover() -> None:
    client = FakeRedisClient()
    first = RedisTimeoutScheduler(30, client=client)
    first.enter("wf-redis-timeout", "REQ_REVIEW_RUNNING")
    first.heartbeat("wf-redis-timeout")
    recovered = RedisTimeoutScheduler(30, client=client)
    assert recovered.running["wf-redis-timeout"]["state"] == "REQ_REVIEW_RUNNING"
    assert recovered.running["wf-redis-timeout"]["heartbeat_at"] >= recovered.running["wf-redis-timeout"]["started_at"]
    recovered.leave("wf-redis-timeout")
    after_leave = RedisTimeoutScheduler(30, client=client)
    assert "wf-redis-timeout" not in after_leave.running
    assert after_leave.tick() == []


def test_redis_fake_restart_recovers_and_ticks_expired_registration() -> None:
    client = FakeRedisClient()
    first = RedisTimeoutScheduler(0.01, client=client)
    first.enter("wf-redis-recover", "CASE_GEN_RUNNING")
    time.sleep(0.02)
    recovered = RedisTimeoutScheduler(0.01, client=client)
    expired = recovered.tick()
    assert expired
    assert expired[0]["workflow_id"] == "wf-redis-recover"
    assert expired[0]["state"] == "CASE_GEN_RUNNING"


def test_redis_unavailable_does_not_fallback_to_sqlite(tmp_path: Path) -> None:
    store = RedisIdempotencyStore(client=FakeRedisClient(fail=True))
    with pytest.raises(RuntimeStoreError, match="unavailable"):
        store.mark("wf-redis-fail", "msg-redis-fail")
    with pytest.raises(RuntimeStoreError, match="unavailable"):
        RedisTimeoutScheduler(30, client=FakeRedisClient(fail=True))
    assert not (tmp_path / "idempotency.sqlite").exists()
    assert not (tmp_path / "timeouts.sqlite").exists()


def test_unsupported_backend_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAS_RUNTIME_STORE", "s3")
    with pytest.raises(RuntimeStoreConfigError, match="unsupported"):
        create_idempotency_store()
    with pytest.raises(RuntimeStoreConfigError, match="unsupported"):
        create_timeout_scheduler(30)


@pytest.mark.redis_integration
def test_real_redis_round_trip() -> None:
    store = create_idempotency_store()
    scheduler = create_timeout_scheduler(30)
    workflow_id = "wf-redis-real"
    store.mark(workflow_id, "msg-redis-real")
    assert store.seen(workflow_id, "msg-redis-real") is True
    assert store.seen("wf-redis-other", "msg-redis-real") is False
    scheduler.enter(workflow_id, "REQ_REVIEW_RUNNING")
    scheduler.heartbeat(workflow_id)
    recovered = create_timeout_scheduler(30)
    assert recovered.running[workflow_id]["state"] == "REQ_REVIEW_RUNNING"
    recovered.leave(workflow_id)
    assert os.environ.get("MAS_REDIS_URL")
