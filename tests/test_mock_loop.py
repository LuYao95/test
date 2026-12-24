from __future__ import annotations

import json
from pathlib import Path

from orchestrator.messages import make_envelope
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def test_mock_loop_blocked_clarify_fail_revise_pass_accept(
    orchestrator: Orchestrator,
    runtime: Runtime,
    workspace: dict[str, Path],
) -> None:
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-mock-loop")

    assert result["state"] == "COMPLETED"
    assert result["req_review"]["overall_status"] == "blocked"
    assert result["case_set"]["generation_status"] == "draft_ready"
    assert result["case_review"]["verdict"] == "pass"
    assert result["human_decision"]["decision"] == "approve"
    assert runtime.human.calls == ["clarify", "accept"]

    workflow_dir = workspace["artifacts"] / "wf-mock-loop"
    assert (workflow_dir / "req_review" / "rr-001.json").exists()
    assert (workflow_dir / "clarification" / "cr-001.json").exists()
    assert (workflow_dir / "case_set" / "cs-001-v1.json").exists()
    assert (workflow_dir / "case_set" / "cs-001-v2.json").exists()
    assert (workflow_dir / "final_report.json").exists()

    events = [
        json.loads(line)["event_type"]
        for line in workspace["audit"].read_text(encoding="utf-8").splitlines()
        if json.loads(line).get("event") == "message"
    ]
    assert "clarification.requested" in events
    assert "revision.requested" in events
    assert "workflow.completed" in events

    transitions = [
        json.loads(line)
        for line in workspace["audit"].read_text(encoding="utf-8").splitlines()
        if json.loads(line).get("event") == "state_transition"
    ]
    states = [item["to"] for item in transitions]
    assert "WAITING_CLARIFICATION" in states
    assert "REVISION_REQUIRED" in states
    assert "AWAITING_FINAL_ACCEPTANCE" in states
    assert states[-1] == "COMPLETED"


def test_duplicate_message_id_is_ignored(orchestrator: Orchestrator, runtime: Runtime) -> None:
    envelope = make_envelope(
        workflow_id="wf-dup",
        correlation_id="corr-dup",
        event_type="doc.ingested",
        source="human",
        target="orchestrator",
        payload={"doc_ref": "artifacts/wf-dup/doc/v1/product_doc.md", "doc_version": "1"},
        message_id="msg-dup-1",
    )
    assert orchestrator._accept(envelope) is True
    assert orchestrator._accept(envelope) is False
    assert runtime.idempotency.seen("wf-dup", "msg-dup-1") is True


def test_same_message_id_in_another_workflow_is_accepted(
    orchestrator: Orchestrator, runtime: Runtime
) -> None:
    first = make_envelope(
        workflow_id="wf-dup-a",
        correlation_id="corr-dup-a",
        event_type="doc.ingested",
        source="human",
        target="orchestrator",
        payload={"doc_ref": "artifacts/wf-dup-a/doc/v1/product_doc.md", "doc_version": "1"},
        message_id="msg-shared-1",
    )
    second = make_envelope(
        workflow_id="wf-dup-b",
        correlation_id="corr-dup-b",
        event_type="doc.ingested",
        source="human",
        target="orchestrator",
        payload={"doc_ref": "artifacts/wf-dup-b/doc/v1/product_doc.md", "doc_version": "1"},
        message_id="msg-shared-1",
    )
    assert orchestrator._accept(first) is True
    assert orchestrator._accept(second) is True
    assert runtime.idempotency.seen("wf-dup-a", "msg-shared-1") is True
    assert runtime.idempotency.seen("wf-dup-b", "msg-shared-1") is True
