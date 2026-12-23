from __future__ import annotations

from pathlib import Path

from orchestrator.human import ScriptedHumanGateway
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator


def test_three_failed_reviews_escalate_to_human(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
        reviewer_always_fail=True,
    )
    orchestrator = Orchestrator(runtime)
    result = orchestrator.run(str(workspace["doc"]), workflow_id="wf-revision-limit")

    assert result["state"] == "COMPLETED"
    assert result["revision_attempt"] == 3
    assert result["case_review"]["verdict"] == "fail"
    assert "escalate" in human.calls
    assert (workspace["artifacts"] / "wf-revision-limit" / "case_set" / "cs-001-v3.json").exists()
