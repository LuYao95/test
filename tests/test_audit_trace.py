from __future__ import annotations

import json
from pathlib import Path

from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def test_audit_can_replay_workflow_by_id(
    orchestrator: Orchestrator,
    runtime: Runtime,
    workspace: dict[str, Path],
) -> None:
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-audit-trace")
    assert result["state"] == "COMPLETED"

    events = runtime.audit.events_for("wf-audit-trace")
    kinds = {item["event"] for item in events}
    assert "message" in kinds
    assert "state_transition" in kinds
    assert "human_decision" in kinds

    decisions = [item["decision"] for item in events if item["event"] == "human_decision"]
    assert "resolve" in decisions
    assert "approve" in decisions

    transitions = [item for item in events if item["event"] == "state_transition"]
    assert transitions[0]["from"] == "INIT"
    assert transitions[-1]["to"] == "COMPLETED"

    raw = [
        json.loads(line)
        for line in workspace["audit"].read_text(encoding="utf-8").splitlines()
        if json.loads(line).get("workflow_id") == "wf-audit-trace"
    ]
    assert raw == events
