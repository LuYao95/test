from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

import httpx

from orchestrator.audit import AuditLog, utc_now
from orchestrator.locks import exclusive_file_lock
from orchestrator.paths import LOGS_DIR
from orchestrator.validator import SchemaValidator

KIND_STATE = {
    "clarify": "WAITING_CLARIFICATION",
    "accept": "AWAITING_FINAL_ACCEPTANCE",
    "escalate": "ESCALATED",
}
KIND_DECISIONS = {
    "clarify": {"resolve"},
    "accept": {"approve", "reject", "revise"},
    "escalate": {"resolve", "revise"},
}


def default_queue_dir() -> Path:
    return LOGS_DIR / "human_queue"


class HumanQueueStore:
    def __init__(self, root: Path | None = None, audit: AuditLog | None = None) -> None:
        self.root = Path(root) if root is not None else default_queue_dir()
        self.pending_dir = self.root / "pending"
        self.submitted_dir = self.root / "submitted"
        self.pending_dir.mkdir(parents=True, exist_ok=True)
        self.submitted_dir.mkdir(parents=True, exist_ok=True)
        self.audit = audit or AuditLog()
        self.validator = SchemaValidator()

    def create_task(
        self,
        *,
        workflow_id: str,
        kind: str,
        questions: Optional[List[str]] = None,
        issues: Optional[List[Dict[str, Any]]] = None,
        review: Optional[Dict[str, Any]] = None,
        reason: str = "",
        artifact_refs: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        decision_id = f"hd-{uuid4().hex[:8]}"
        task = {
            "decision_id": decision_id,
            "workflow_id": workflow_id,
            "kind": kind,
            "state": KIND_STATE[kind],
            "status": "pending",
            "questions": list(questions or []),
            "issues": list(issues or []),
            "review": dict(review or {}),
            "reason": reason,
            "artifact_refs": list(artifact_refs or []),
            "created_at": utc_now(),
        }
        self._write_json(self._pending_path(decision_id), task)
        self.audit.write(
            "human_task_created",
            workflow_id=workflow_id,
            decision_id=decision_id,
            kind=kind,
            state=task["state"],
        )
        notify_pending_task(task, self.audit)
        return task

    def list_pending(self, record_audit: bool = True) -> List[Dict[str, Any]]:
        tasks = []
        for path in sorted(self.pending_dir.glob("*.json")):
            task = self._read_json(path)
            if not task:
                continue
            if self._submitted_path(task["decision_id"]).exists():
                continue
            tasks.append(task)
        if record_audit:
            self.audit.write("human_task_listed", pending_count=len(tasks))
        return tasks

    def get_task(self, decision_id: str) -> Optional[Dict[str, Any]]:
        pending = self._read_json(self._pending_path(decision_id))
        submitted = self._read_json(self._submitted_path(decision_id))
        if submitted:
            task = dict(pending or {})
            task.update({"status": "submitted", "submission": submitted})
            return task
        return pending

    def submit(
        self,
        decision_id: str,
        payload: Dict[str, Any],
        *,
        authorized: bool,
    ) -> Dict[str, Any]:
        if not authorized:
            self.audit.write("human_auth_failed", decision_id=decision_id, reason="unauthorized")
            raise PermissionError("unauthorized")

        existing = self._read_json(self._submitted_path(decision_id))
        if existing:
            self.audit.write(
                "human_decision_duplicate",
                workflow_id=existing.get("workflow_id"),
                decision_id=decision_id,
            )
            return {"status": "duplicate", "submission": existing}

        pending = self._read_json(self._pending_path(decision_id))
        if not pending:
            self.audit.write("human_decision_rejected", decision_id=decision_id, reason="task not found")
            raise KeyError(decision_id)

        answers = payload.get("answers")
        decision = {key: value for key, value in payload.items() if key != "answers"}
        decision.setdefault("decision_id", decision_id)
        decision.setdefault("workflow_id", pending["workflow_id"])
        decision.setdefault("decided_at", utc_now())
        decision.setdefault("notes", "")
        if decision.get("decision_id") != decision_id:
            raise ValueError("decision_id mismatch")
        if decision.get("workflow_id") != pending["workflow_id"]:
            raise ValueError("workflow_id mismatch")
        allowed = KIND_DECISIONS[pending["kind"]]
        if decision.get("decision") not in allowed:
            raise ValueError(f"decision must be one of {sorted(allowed)}")
        self.validator.validate("human_decision", decision)
        if pending["kind"] == "clarify":
            answers = list(answers or _answers_from_notes(pending.get("questions") or [], decision.get("notes") or ""))
            if len(answers) < len(pending.get("questions") or []):
                raise ValueError("clarification answers are required")

        submission = {
            "decision": decision,
            "answers": answers or [],
            "submitted_at": utc_now(),
        }
        self._write_json(self._submitted_path(decision_id), submission)
        pending["status"] = "submitted"
        self._write_json(self._pending_path(decision_id), pending)
        self.audit.write(
            "human_decision_submitted",
            workflow_id=pending["workflow_id"],
            decision_id=decision_id,
            decision=decision.get("decision"),
            kind=pending["kind"],
        )
        return {"status": "accepted", "submission": submission}

    def wait_for_submission(self, decision_id: str, timeout_seconds: float = 3600) -> Dict[str, Any]:
        deadline = time.time() + timeout_seconds
        path = self._submitted_path(decision_id)
        while time.time() < deadline:
            payload = self._read_json(path)
            if payload:
                return payload
            time.sleep(0.05)
        raise TimeoutError(f"timed out waiting for human decision: {decision_id}")

    def _pending_path(self, decision_id: str) -> Path:
        return self.pending_dir / f"{decision_id}.json"

    def _submitted_path(self, decision_id: str) -> Path:
        return self.submitted_dir / f"{decision_id}.json"

    def _write_json(self, path: Path, payload: Dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with exclusive_file_lock(path):
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _read_json(self, path: Path) -> Optional[Dict[str, Any]]:
        if not path.exists():
            return None
        with exclusive_file_lock(path):
            return json.loads(path.read_text(encoding="utf-8"))


class QueueHumanGateway:
    def __init__(self, store: HumanQueueStore, timeout_seconds: float = 3600) -> None:
        self.store = store
        self.timeout_seconds = timeout_seconds

    def clarify(self, workflow_id: str, questions: list[str], issues: list[dict[str, Any]]) -> dict[str, Any]:
        task = self.store.create_task(
            workflow_id=workflow_id,
            kind="clarify",
            questions=questions,
            issues=issues,
        )
        submitted = self.store.wait_for_submission(task["decision_id"], self.timeout_seconds)
        decision = dict(submitted["decision"])
        decision["decision_id"] = task["decision_id"]
        return {"decision": decision, "answers": list(submitted.get("answers") or [])}

    def accept(self, workflow_id: str, review: dict[str, Any]) -> dict[str, Any]:
        task = self.store.create_task(workflow_id=workflow_id, kind="accept", review=review)
        submitted = self.store.wait_for_submission(task["decision_id"], self.timeout_seconds)
        decision = dict(submitted["decision"])
        decision["decision_id"] = task["decision_id"]
        return {"decision": decision}

    def escalate(self, workflow_id: str, reason: str, artifact_refs: list[dict[str, str]]) -> dict[str, Any]:
        task = self.store.create_task(
            workflow_id=workflow_id,
            kind="escalate",
            reason=reason,
            artifact_refs=artifact_refs,
        )
        submitted = self.store.wait_for_submission(task["decision_id"], self.timeout_seconds)
        decision = dict(submitted["decision"])
        decision["decision_id"] = task["decision_id"]
        return {"decision": decision}


def token_authorized(provided: str | None, expected: str | None = None) -> bool:
    secret = expected if expected is not None else os.environ.get("MAS_HUMAN_TOKEN") or ""
    if not secret or not provided:
        return False
    return provided == secret


def extract_bearer(header: str | None) -> str:
    raw = (header or "").strip()
    if raw.lower().startswith("bearer "):
        return raw[7:].strip()
    return raw


def notify_pending_task(task: Dict[str, Any], audit: AuditLog) -> None:
    url = (os.environ.get("MAS_HUMAN_WEBHOOK") or "").strip()
    if not url:
        return
    summary = {
        "workflow_id": task["workflow_id"],
        "decision_id": task["decision_id"],
        "kind": task["kind"],
        "state": task["state"],
        "reply_hint": f"/human/tasks/{task['decision_id']}",
    }
    try:
        response = httpx.post(url, json=summary, timeout=5)
        audit.write(
            "human_task_notified",
            workflow_id=task["workflow_id"],
            decision_id=task["decision_id"],
            status_code=response.status_code,
        )
    except Exception as exc:
        audit.write(
            "human_task_notify_failed",
            workflow_id=task["workflow_id"],
            decision_id=task["decision_id"],
            reason=str(exc),
        )


def _answers_from_notes(questions: List[str], notes: str) -> List[str]:
    lines = [line.strip() for line in notes.splitlines() if line.strip()]
    answers = []
    for index, question in enumerate(questions):
        if index < len(lines) and "=>" in lines[index]:
            answers.append(lines[index])
        elif index < len(lines):
            answers.append(f"{question} => {lines[index]}")
    return answers
