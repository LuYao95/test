from __future__ import annotations

import time
from pathlib import Path

from orchestrator.human import ScriptedHumanGateway
from orchestrator.mock_agents import MockAgents
from orchestrator.runtime import Runtime
from orchestrator.state_machine import Orchestrator
from orchestrator.timeout import TimeoutScheduler


class SlowReviewer(MockAgents):
    def requirement_reviewer(self, doc_ref: str, doc_text: str, workflow_id: str = "") -> dict:
        time.sleep(0.2)
        return super().requirement_reviewer(doc_ref, doc_text, workflow_id=workflow_id)


def test_tick_timeouts_reports_expired_running_state() -> None:
    scheduler = TimeoutScheduler(0.01)
    scheduler.enter("wf-timeout", "REQ_REVIEW_RUNNING")
    time.sleep(0.02)
    expired = scheduler.tick()
    assert expired
    assert expired[0]["workflow_id"] == "wf-timeout"
    assert expired[0]["state"] == "REQ_REVIEW_RUNNING"


def test_agent_timeout_retries_then_escalates(workspace: dict[str, Path]) -> None:
    human = ScriptedHumanGateway(escalation="resolve")
    runtime = Runtime(
        mock=True,
        human=human,
        artifacts_root=workspace["artifacts"],
        audit_path=workspace["audit"],
        idempotency_path=workspace["idempotency"],
    )
    runtime.config["state_timeout_seconds"] = 0.05
    runtime.config["timeout_retries"] = 1
    runtime.timeout.timeout_seconds = 0.05
    runtime.agents = SlowReviewer()
    result = Orchestrator(runtime).run(str(workspace["doc"]), workflow_id="wf-agent-timeout")

    assert result["state"] == "COMPLETED"
    assert result["agent_failed"] is True
    assert "timed out" in (result.get("escalation_reason") or "")
    assert "escalate" in human.calls
    events = [
        line for line in workspace["audit"].read_text(encoding="utf-8").splitlines() if "agent_timeout" in line
    ]
    assert events
    assert "timeout_seconds" in events[0]
    assert "retry_count" in events[0]
    assert "REQ_REVIEW_RUNNING" in events[0]
