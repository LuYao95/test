from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from orchestrator.locks import exclusive_file_lock
from orchestrator.paths import LOGS_DIR


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class AuditLog:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (LOGS_DIR / "audit.jsonl")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: str, **fields: Any) -> dict[str, Any]:
        record = {
            "log_id": f"log-{uuid4().hex[:12]}",
            "event": event,
            "timestamp": utc_now(),
            **fields,
        }
        with exclusive_file_lock(self.path):
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def message(self, envelope: dict[str, Any]) -> dict[str, Any]:
        return self.write(
            "message",
            workflow_id=envelope.get("workflow_id"),
            correlation_id=envelope.get("correlation_id"),
            message_id=envelope.get("message_id"),
            event_type=envelope.get("event_type"),
            source=envelope.get("source"),
            target=envelope.get("target"),
        )

    def human_decision(
        self,
        workflow_id: str,
        correlation_id: str,
        decision: dict[str, Any],
        message_id: str | None = None,
    ) -> dict[str, Any]:
        return self.write(
            "human_decision",
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            decision_id=decision.get("decision_id"),
            decision=decision.get("decision"),
            notes=decision.get("notes"),
            message_id=message_id,
        )

    def events_for(self, workflow_id: str) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        events = []
        with exclusive_file_lock(self.path):
            lines = self.path.read_text(encoding="utf-8").splitlines()
        for line in lines:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("workflow_id") == workflow_id:
                events.append(record)
        return events

    def transition(
        self,
        workflow_id: str,
        correlation_id: str,
        from_state: str,
        to_state: str,
        reason: str,
        message_id: str | None = None,
    ) -> dict[str, Any]:
        return self.write(
            "state_transition",
            workflow_id=workflow_id,
            correlation_id=correlation_id,
            **{"from": from_state, "to": to_state},
            reason=reason,
            message_id=message_id,
        )
