from __future__ import annotations

import os
import time
from typing import Any, Protocol

from orchestrator.errors import RuntimeStoreConfigError, RuntimeStoreError
from orchestrator.timeout import TimeoutScheduler


class RedisClient(Protocol):
    def set_nx(self, key: str, value: str) -> bool:
        ...

    def exists(self, key: str) -> bool:
        ...

    def hset(self, key: str, mapping: dict[str, str]) -> None:
        ...

    def hgetall(self, key: str) -> dict[str, str]:
        ...

    def delete(self, key: str) -> None:
        ...

    def sadd(self, key: str, member: str) -> None:
        ...

    def srem(self, key: str, member: str) -> None:
        ...

    def smembers(self, key: str) -> set[str]:
        ...


class FakeRedisClient:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.strings: dict[str, str] = {}
        self.hashes: dict[str, dict[str, str]] = {}
        self.sets: dict[str, set[str]] = {}

    def set_nx(self, key: str, value: str) -> bool:
        self._raise_if_failed()
        if key in self.strings:
            return False
        self.strings[key] = value
        return True

    def exists(self, key: str) -> bool:
        self._raise_if_failed()
        return key in self.strings

    def hset(self, key: str, mapping: dict[str, str]) -> None:
        self._raise_if_failed()
        current = self.hashes.setdefault(key, {})
        current.update(mapping)

    def hgetall(self, key: str) -> dict[str, str]:
        self._raise_if_failed()
        return dict(self.hashes.get(key, {}))

    def delete(self, key: str) -> None:
        self._raise_if_failed()
        self.hashes.pop(key, None)
        self.strings.pop(key, None)

    def sadd(self, key: str, member: str) -> None:
        self._raise_if_failed()
        self.sets.setdefault(key, set()).add(member)

    def srem(self, key: str, member: str) -> None:
        self._raise_if_failed()
        members = self.sets.get(key)
        if members is not None:
            members.discard(member)

    def smembers(self, key: str) -> set[str]:
        self._raise_if_failed()
        return set(self.sets.get(key, set()))

    def _raise_if_failed(self) -> None:
        if self.fail:
            raise RuntimeStoreError("redis backend unavailable")


class RedisPyClient:
    def __init__(self, url: str) -> None:
        try:
            import redis
        except ImportError as exc:
            raise RuntimeStoreConfigError("redis package is required when MAS_RUNTIME_STORE=redis") from exc
        self._redis_error = redis.RedisError
        self._client = redis.Redis.from_url(url, decode_responses=True)
        try:
            self._client.ping()
        except (self._redis_error, OSError) as exc:
            raise RuntimeStoreError("redis backend unavailable") from exc

    def set_nx(self, key: str, value: str) -> bool:
        try:
            return bool(self._client.set(key, value, nx=True))
        except self._redis_error as exc:
            raise RuntimeStoreError("redis write failed") from exc

    def exists(self, key: str) -> bool:
        try:
            return bool(self._client.exists(key))
        except self._redis_error as exc:
            raise RuntimeStoreError("redis read failed") from exc

    def hset(self, key: str, mapping: dict[str, str]) -> None:
        try:
            self._client.hset(key, mapping=mapping)
        except self._redis_error as exc:
            raise RuntimeStoreError("redis write failed") from exc

    def hgetall(self, key: str) -> dict[str, str]:
        try:
            return dict(self._client.hgetall(key))
        except self._redis_error as exc:
            raise RuntimeStoreError("redis read failed") from exc

    def delete(self, key: str) -> None:
        try:
            self._client.delete(key)
        except self._redis_error as exc:
            raise RuntimeStoreError("redis write failed") from exc

    def sadd(self, key: str, member: str) -> None:
        try:
            self._client.sadd(key, member)
        except self._redis_error as exc:
            raise RuntimeStoreError("redis write failed") from exc

    def srem(self, key: str, member: str) -> None:
        try:
            self._client.srem(key, member)
        except self._redis_error as exc:
            raise RuntimeStoreError("redis write failed") from exc

    def smembers(self, key: str) -> set[str]:
        try:
            return set(self._client.smembers(key))
        except self._redis_error as exc:
            raise RuntimeStoreError("redis read failed") from exc


def load_redis_url() -> str:
    url = (os.environ.get("MAS_REDIS_URL") or "").strip()
    if not url:
        raise RuntimeStoreConfigError("MAS_REDIS_URL is required when MAS_RUNTIME_STORE=redis")
    return url


def create_redis_client(client: RedisClient | None = None) -> RedisClient:
    if client is not None:
        return client
    return RedisPyClient(load_redis_url())


class RedisIdempotencyStore:
    def __init__(self, client: RedisClient | None = None, prefix: str = "mas") -> None:
        self.client = create_redis_client(client)
        self.prefix = prefix

    def seen(self, workflow_id: str, message_id: str) -> bool:
        return self.client.exists(self._key(workflow_id, message_id))

    def mark(self, workflow_id: str, message_id: str) -> None:
        self.client.set_nx(self._key(workflow_id, message_id), "1")

    def _key(self, workflow_id: str, message_id: str) -> str:
        return f"{self.prefix}:seen:{workflow_id}:{message_id}"


class RedisTimeoutScheduler(TimeoutScheduler):
    def __init__(
        self,
        timeout_seconds: float,
        client: RedisClient | None = None,
        prefix: str = "mas",
    ) -> None:
        self.timeout_seconds = float(timeout_seconds)
        self.path = None
        self.running: dict[str, dict[str, Any]] = {}
        self.client = create_redis_client(client)
        self.prefix = prefix
        self._recover()

    def _recover(self) -> None:
        self.running = {}
        for workflow_id in self.client.smembers(self._index_key()):
            payload = self.client.hgetall(self._timeout_key(workflow_id))
            if not payload:
                continue
            try:
                self.running[workflow_id] = {
                    "state": payload["state"],
                    "started_at": float(payload["started_at"]),
                    "heartbeat_at": float(payload["heartbeat_at"]),
                }
            except (KeyError, TypeError, ValueError) as exc:
                raise RuntimeStoreError("redis timeout registration is incomplete") from exc

    def enter(self, workflow_id: str, state: str) -> None:
        now = time.time()
        self.running[workflow_id] = {"state": state, "started_at": now, "heartbeat_at": now}
        self.client.hset(
            self._timeout_key(workflow_id),
            {
                "state": state,
                "started_at": str(now),
                "heartbeat_at": str(now),
            },
        )
        self.client.sadd(self._index_key(), workflow_id)

    def heartbeat(self, workflow_id: str) -> None:
        info = self.running.get(workflow_id)
        if info is None:
            return
        now = time.time()
        info["heartbeat_at"] = now
        self.client.hset(self._timeout_key(workflow_id), {"heartbeat_at": str(now)})

    def leave(self, workflow_id: str) -> None:
        info = self.running.pop(workflow_id, None)
        if info is None:
            return
        self.client.delete(self._timeout_key(workflow_id))
        self.client.srem(self._index_key(), workflow_id)

    def tick(self) -> list[dict[str, Any]]:
        self._recover()
        return super().tick()

    def _index_key(self) -> str:
        return f"{self.prefix}:timeouts"

    def _timeout_key(self, workflow_id: str) -> str:
        return f"{self.prefix}:timeout:{workflow_id}"
