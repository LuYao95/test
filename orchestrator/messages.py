from __future__ import annotations

from typing import Any
from uuid import uuid4

from orchestrator.audit import utc_now


def make_envelope(
    *,
    workflow_id: str,
    correlation_id: str,
    event_type: str,
    source: str,
    target: str,
    payload: dict[str, Any],
    artifact_refs: list[dict[str, str]] | None = None,
    attempt: int = 0,
    requires_human: bool = False,
    message_id: str | None = None,
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "message_id": message_id or f"msg-{uuid4().hex[:12]}",
        "workflow_id": workflow_id,
        "correlation_id": correlation_id,
        "event_type": event_type,
        "source": source,
        "target": target,
        "occurred_at": utc_now(),
        "attempt": attempt,
        "requires_human": requires_human,
        "artifact_refs": artifact_refs or [],
        "payload": payload,
    }
