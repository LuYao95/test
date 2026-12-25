from __future__ import annotations

import hashlib
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

import httpx

from orchestrator.human import ScriptedHumanGateway
from orchestrator.human_queue import HumanQueueStore, QueueHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def _digest_tree(root: Path) -> dict[str, str]:
    digest = {}
    if not root.exists():
        return digest
    for path in sorted(root.rglob("*")):
        if path.is_file():
            digest[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest


def _wait_pending(store: HumanQueueStore, kind: str, timeout: float = 5) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        tasks = [item for item in store.list_pending(record_audit=False) if item["kind"] == kind]
        if tasks:
            return tasks[0]
        time.sleep(0.05)
    raise AssertionError(f"pending task not found: {kind}")


def _start_queue_workflow(workspace: dict[str, Path], store: HumanQueueStore, workflow_id: str):
    runtime = Runtime(
        mock=True,
        human=QueueHumanGateway(store, timeout_seconds=8),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    result: dict = {}

    def _run() -> None:
        result["value"] = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id=workflow_id)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread, result


def test_queue_lists_clarify_and_accept_then_resumes(workspace: dict[str, Path]) -> None:
    from orchestrator.audit import AuditLog

    store = HumanQueueStore(workspace["root"] / "human_queue", audit=AuditLog(workspace["audit"]))
    thread, result = _start_queue_workflow(workspace, store, "wf-human-queue")

    clarify = _wait_pending(store, "clarify")
    assert clarify["state"] == "WAITING_CLARIFICATION"
    before = _digest_tree(workspace["artifacts"] / "wf-human-queue")
    listed = store.list_pending()
    assert listed
    assert _digest_tree(workspace["artifacts"] / "wf-human-queue") == before

    scripted = ScriptedHumanGateway()
    clarified = scripted.clarify("wf-human-queue", clarify["questions"], clarify["issues"])
    submitted = store.submit(
        clarify["decision_id"],
        {
            "decision_id": clarify["decision_id"],
            "workflow_id": "wf-human-queue",
            "decision": "resolve",
            "notes": clarified["decision"]["notes"],
            "decided_at": clarified["decision"]["decided_at"],
            "answered_issue_ids": clarified["decision"].get("answered_issue_ids") or [],
            "answers": clarified["answers"],
        },
        authorized=True,
    )
    assert submitted["status"] == "accepted"

    accept = _wait_pending(store, "accept")
    assert accept["state"] == "AWAITING_FINAL_ACCEPTANCE"
    store.submit(
        accept["decision_id"],
        {
            "decision_id": accept["decision_id"],
            "workflow_id": "wf-human-queue",
            "decision": "approve",
            "notes": "queue approve",
            "decided_at": clarified["decision"]["decided_at"],
        },
        authorized=True,
    )
    thread.join(timeout=8)
    assert result["value"]["state"] == "COMPLETED"

    duplicate = store.submit(
        accept["decision_id"],
        {
            "decision_id": accept["decision_id"],
            "workflow_id": "wf-human-queue",
            "decision": "approve",
            "notes": "again",
            "decided_at": clarified["decision"]["decided_at"],
        },
        authorized=True,
    )
    assert duplicate["status"] == "duplicate"

    audit = workspace["audit"].read_text(encoding="utf-8")
    assert "human_task_created" in audit
    assert "human_task_listed" in audit
    assert "human_decision_submitted" in audit
    assert "human_decision_duplicate" in audit


def test_queue_lists_escalated_task(workspace: dict[str, Path]) -> None:
    from orchestrator.audit import AuditLog

    store = HumanQueueStore(workspace["root"] / "human_queue", audit=AuditLog(workspace["audit"]))
    runtime = Runtime(
        mock=True,
        human=QueueHumanGateway(store, timeout_seconds=8),
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        reviewer_always_fail=True,
    )
    result: dict = {}

    def _run() -> None:
        result["value"] = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-human-escalate")

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    clarify = _wait_pending(store, "clarify")
    scripted = ScriptedHumanGateway()
    clarified = scripted.clarify("wf-human-escalate", clarify["questions"], clarify["issues"])
    store.submit(
        clarify["decision_id"],
        {
            "decision_id": clarify["decision_id"],
            "workflow_id": "wf-human-escalate",
            "decision": "resolve",
            "notes": clarified["decision"]["notes"],
            "decided_at": clarified["decision"]["decided_at"],
            "answered_issue_ids": clarified["decision"].get("answered_issue_ids") or [],
            "answers": clarified["answers"],
        },
        authorized=True,
    )
    escalate = _wait_pending(store, "escalate", timeout=8)
    assert escalate["state"] == "ESCALATED"
    store.submit(
        escalate["decision_id"],
        {
            "decision_id": escalate["decision_id"],
            "workflow_id": "wf-human-escalate",
            "decision": "resolve",
            "notes": "queue resolve",
            "decided_at": clarified["decision"]["decided_at"],
        },
        authorized=True,
    )
    thread.join(timeout=8)
    assert result["value"]["state"] == "COMPLETED"


def test_unauthorized_submit_is_rejected_and_audited(workspace: dict[str, Path]) -> None:
    from orchestrator.audit import AuditLog

    store = HumanQueueStore(workspace["root"] / "human_queue", audit=AuditLog(workspace["audit"]))
    task = store.create_task(workflow_id="wf-auth", kind="accept", review={"verdict": "pass"})
    try:
        store.submit(
            task["decision_id"],
            {
                "decision_id": task["decision_id"],
                "workflow_id": "wf-auth",
                "decision": "approve",
                "notes": "no",
                "decided_at": "2026-12-25T00:00:00Z",
            },
            authorized=False,
        )
        raise AssertionError("unauthorized submit should fail")
    except PermissionError:
        pass
    audit = workspace["audit"].read_text(encoding="utf-8")
    assert "human_auth_failed" in audit
    assert "MAS_HUMAN_TOKEN" not in audit
    assert store.get_task(task["decision_id"])["status"] == "pending"


def test_http_api_requires_token_and_hides_secret(workspace: dict[str, Path], monkeypatch) -> None:
    from orchestrator.audit import AuditLog
    from orchestrator.human_api import make_handler

    monkeypatch.setenv("MAS_HUMAN_TOKEN", "secret-token-value")
    store = HumanQueueStore(workspace["root"] / "human_queue", audit=AuditLog(workspace["audit"]))
    task = store.create_task(workflow_id="wf-http", kind="escalate", reason="need human")
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(store))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        denied_list = httpx.get(f"{base}/human/tasks?status=pending", timeout=5)
        assert denied_list.status_code == 401
        assert "secret-token-value" not in denied_list.text

        listed = httpx.get(
            f"{base}/human/tasks?status=pending",
            headers={"Authorization": "Bearer secret-token-value"},
            timeout=5,
        )
        assert listed.status_code == 200
        assert listed.json()["tasks"][0]["decision_id"] == task["decision_id"]
        assert "secret-token-value" not in listed.text

        denied = httpx.post(
            f"{base}/human/tasks/{task['decision_id']}/decision",
            json={
                "decision_id": task["decision_id"],
                "workflow_id": "wf-http",
                "decision": "resolve",
                "notes": "ok",
                "decided_at": "2026-12-25T00:00:00Z",
            },
            timeout=5,
        )
        assert denied.status_code == 401
        assert "secret-token-value" not in denied.text

        accepted = httpx.post(
            f"{base}/human/tasks/{task['decision_id']}/decision",
            headers={"Authorization": "Bearer secret-token-value"},
            json={
                "decision_id": task["decision_id"],
                "workflow_id": "wf-http",
                "decision": "resolve",
                "notes": "ok",
                "decided_at": "2026-12-25T00:00:00Z",
            },
            timeout=5,
        )
        assert accepted.status_code == 200
        assert accepted.json()["status"] == "accepted"
        assert "secret-token-value" not in accepted.text
        assert "secret-token-value" not in workspace["audit"].read_text(encoding="utf-8")
    finally:
        server.shutdown()
        server.server_close()


def test_webhook_failure_does_not_block_task_creation(workspace: dict[str, Path], monkeypatch) -> None:
    from orchestrator.audit import AuditLog

    monkeypatch.setenv("MAS_HUMAN_WEBHOOK", "http://127.0.0.1:1/notify")
    store = HumanQueueStore(workspace["root"] / "human_queue", audit=AuditLog(workspace["audit"]))
    task = store.create_task(workflow_id="wf-hook", kind="accept", review={"verdict": "pass"})
    assert task["status"] == "pending"
    audit = workspace["audit"].read_text(encoding="utf-8")
    assert "human_task_created" in audit
    assert "human_task_notify_failed" in audit
